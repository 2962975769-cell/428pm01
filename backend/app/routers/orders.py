from typing import Optional, List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_, desc, func
from sqlalchemy.orm import selectinload
from decimal import Decimal
import logging

from app.database import get_async_db
from app.models import (
    Order, OrderItem, OrderStatus, OrderPayment, OrderLogistics, OrderAfterSales,
    Cart, CartItem, Product, ProductSKU, Address, Coupon, CouponUsage,
    Point, PointTransaction, User
)
from app.schemas.order import (
    OrderResponse,
    OrderListResponse,
    OrderItemResponse,
    CreateOrderRequest,
    OrderPaymentResponse,
    OrderLogisticsResponse,
    AfterSalesRequest,
    AfterSalesResponse
)
from app.schemas.common import ResponseModel, PaginatedResponse, SuccessResponse, PaginationParams
from app.core.dependencies import get_current_active_user
from app.core.security import generate_order_no
from app.models.recommendation import UserBehavior

logger = logging.getLogger(__name__)

router = APIRouter()

async def record_order_behavior(db: AsyncSession, user_id: int, product_id: int, behavior_type: str):
    behavior = UserBehavior(
        user_id=user_id,
        product_id=product_id,
        behavior_type=behavior_type
    )
    db.add(behavior)
    await db.commit()

@router.post("/create", response_model=ResponseModel[OrderResponse])
async def create_order(
    request: CreateOrderRequest,
    background_tasks: BackgroundTasks,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    cart_result = await db.execute(
        select(Cart).options(
            selectinload(Cart.items).options(
                selectinload(CartItem.product),
                selectinload(CartItem.sku_id)
            )
        ).where(Cart.user_id == current_user.id)
    )
    cart = cart_result.scalar_one_or_none()
    
    if not cart or not cart.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="购物车为空"
        )
    
    selected_items = [item for item in cart.items if item.is_selected]
    if not selected_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请选择要购买的商品"
        )
    
    for item in selected_items:
        product = item.product
        if not product or product.status != "active":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"商品 {item.product_id} 已下架"
            )
        
        if item.sku_id:
            sku_result = await db.execute(
                select(ProductSKU).where(ProductSKU.id == item.sku_id)
            )
            sku = sku_result.scalar_one_or_none()
            if sku and sku.stock_quantity < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"商品 {product.name} 库存不足"
                )
        else:
            if product.stock_quantity < item.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"商品 {product.name} 库存不足"
                )
    
    address_result = await db.execute(
        select(Address).where(
            Address.id == request.address_id,
            Address.user_id == current_user.id
        )
    )
    address = address_result.scalar_one_or_none()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="收货地址不存在"
        )
    
    subtotal = sum(item.total_price for item in selected_items)
    shipping_fee = Decimal(0)
    discount_amount = Decimal(0)
    coupon_discount = Decimal(0)
    points_discount = Decimal(0)
    points_used = 0
    
    if request.coupon_code:
        coupon_result = await db.execute(
            select(Coupon).where(
                Coupon.coupon_code == request.coupon_code,
                Coupon.status == "active"
            )
        )
        coupon = coupon_result.scalar_one_or_none()
        
        if coupon:
            if coupon.min_order_amount and subtotal < coupon.min_order_amount:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"订单金额未达到优惠券使用门槛 {coupon.min_order_amount}"
                )
            
            if coupon.type == "fixed_amount":
                coupon_discount = coupon.discount_amount or Decimal(0)
            elif coupon.type == "percentage":
                discount_percent = coupon.discount_percent or 0
                coupon_discount = subtotal * Decimal(discount_percent) / 100
                if coupon.max_discount_amount and coupon_discount > coupon.max_discount_amount:
                    coupon_discount = coupon.max_discount_amount
    
    if request.use_points and current_user.points_balance > 0:
        point_rate = Decimal(100)
        max_points_usage = min(
            current_user.points_balance,
            int(subtotal * point_rate)
        )
        points_used = min(max_points_usage, request.use_points) if request.use_points else max_points_usage
        points_discount = Decimal(points_used) / point_rate
    
    total_amount = subtotal + shipping_fee - discount_amount - coupon_discount - points_discount
    total_amount = max(total_amount, Decimal(0))
    
    order_no = generate_order_no()
    
    order = Order(
        order_no=order_no,
        user_id=current_user.id,
        status=OrderStatus.PENDING_PAYMENT,
        subtotal_amount=subtotal,
        shipping_fee=shipping_fee,
        discount_amount=discount_amount,
        coupon_discount=coupon_discount,
        points_discount=points_discount,
        total_amount=total_amount,
        shipping_address_id=address.id,
        shipping_address={
            "name": address.name,
            "phone": address.phone,
            "province": address.province,
            "city": address.city,
            "district": address.district,
            "street": address.street,
            "detail": address.detail,
            "full_address": address.full_address
        },
        shipping_method=request.shipping_method,
        customer_notes=request.customer_notes,
        points_used=points_used
    )
    db.add(order)
    await db.flush()
    
    for item in selected_items:
        product = item.product
        order_item = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            sku_id=item.sku_id,
            product_name=product.name,
            sku_code=item.selected_attributes.get("sku_code") if item.selected_attributes else None,
            quantity=item.quantity,
            unit_price=item.unit_price,
            total_price=item.total_price,
            attributes=item.selected_attributes or {},
            image=product.main_image
        )
        db.add(order_item)
        
        if item.sku_id:
            await db.execute(
                update(ProductSKU).where(ProductSKU.id == item.sku_id).values(
                    stock_quantity=ProductSKU.stock_quantity - item.quantity
                )
            )
        
        await db.execute(
            update(Product).where(Product.id == item.product_id).values(
                stock_quantity=Product.stock_quantity - item.quantity
            )
        )
        
        background_tasks.add_task(
            record_order_behavior,
            db, current_user.id, item.product_id, "purchase"
        )
    
    if points_used > 0:
        point_transaction = PointTransaction(
            transaction_no=generate_order_no("PT"),
            user_id=current_user.id,
            type="spend",
            status="completed",
            points=points_used,
            balance_before=current_user.points_balance,
            balance_after=current_user.points_balance - points_used,
            source="order",
            source_id=str(order.id),
            description=f"订单 {order_no} 使用积分抵扣"
        )
        db.add(point_transaction)
        
        current_user.points_balance -= points_used
    
    if coupon_discount > 0 and request.coupon_code:
        coupon_usage = CouponUsage(
            coupon_id=coupon.id,
            user_id=current_user.id,
            order_id=order.id,
            usage_no=generate_order_no("CU"),
            discount_amount=coupon_discount,
            order_amount=subtotal
        )
        db.add(coupon_usage)
        
        await db.execute(
            update(Coupon).where(Coupon.id == coupon.id).values(
                used_quantity=Coupon.used_quantity + 1
            )
        )
    
    for item in selected_items:
        await db.delete(item)
    
    cart.total_quantity = 0
    cart.total_amount = Decimal(0)
    
    await db.commit()
    await db.refresh(order)
    
    items_result = await db.execute(
        select(OrderItem).where(OrderItem.order_id == order.id)
    )
    order_items = items_result.scalars().all()
    
    order_response = OrderResponse(
        **OrderResponse.model_validate(order).model_dump(),
        items=[OrderItemResponse.model_validate(item) for item in order_items]
    )
    
    return ResponseModel(
        success=True,
        code=200,
        message="订单创建成功",
        data=order_response
    )

@router.get("/", response_model=PaginatedResponse[OrderListResponse])
async def get_orders(
    status: Optional[str] = None,
    pagination: PaginationParams = Depends(),
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(Order).where(Order.user_id == current_user.id)
    
    if status:
        query = query.where(Order.status == status)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(Order.created_at.desc())
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query.options(
        selectinload(Order.items)
    ))
    orders = result.scalars().unique().all()
    
    order_responses = []
    for order in orders:
        order_dict = OrderListResponse.model_validate(order).model_dump()
        order_dict["item_count"] = len(order.items)
        if order.items:
            first_item = order.items[0]
            order_dict["first_product_name"] = first_item.product_name
            order_dict["first_product_image"] = first_item.image
        order_responses.append(OrderListResponse(**order_dict))
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=order_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.get("/{order_id}", response_model=ResponseModel[OrderResponse])
async def get_order(
    order_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Order).options(
            selectinload(Order.items),
            selectinload(Order.payments),
            selectinload(Order.logistics)
        ).where(
            Order.id == order_id,
            Order.user_id == current_user.id
        )
    )
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    order_response = OrderResponse(
        **OrderResponse.model_validate(order).model_dump(),
        items=[OrderItemResponse.model_validate(item) for item in order.items],
        payments=[OrderPaymentResponse.model_validate(p) for p in order.payments] if order.payments else [],
        logistics=OrderLogisticsResponse.model_validate(order.logistics) if order.logistics else None
    )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=order_response
    )

@router.post("/{order_id}/cancel", response_model=ResponseModel[SuccessResponse])
async def cancel_order(
    order_id: int,
    cancel_reason: Optional[str] = None,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Order).options(
            selectinload(Order.items)
        ).where(
            Order.id == order_id,
            Order.user_id == current_user.id
        )
    )
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status not in [OrderStatus.PENDING_PAYMENT, OrderStatus.PAID]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前订单状态无法取消"
        )
    
    order.status = OrderStatus.CANCELLED
    order.cancelled_at = datetime.utcnow()
    order.cancel_reason = cancel_reason
    
    for item in order.items:
        if item.sku_id:
            await db.execute(
                update(ProductSKU).where(ProductSKU.id == item.sku_id).values(
                    stock_quantity=ProductSKU.stock_quantity + item.quantity
                )
            )
        
        await db.execute(
            update(Product).where(Product.id == item.product_id).values(
                stock_quantity=Product.stock_quantity + item.quantity
            )
        )
    
    if order.points_used > 0:
        point_transaction = PointTransaction(
            transaction_no=generate_order_no("PT"),
            user_id=current_user.id,
            type="refund",
            status="completed",
            points=order.points_used,
            balance_before=current_user.points_balance,
            balance_after=current_user.points_balance + order.points_used,
            source="order_cancel",
            source_id=str(order.id),
            description=f"订单 {order.order_no} 取消，积分退回"
        )
        db.add(point_transaction)
        
        current_user.points_balance += order.points_used
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="订单取消成功",
        data=SuccessResponse()
    )

@router.post("/{order_id}/confirm", response_model=ResponseModel[SuccessResponse])
async def confirm_order_receipt(
    order_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Order).where(
            Order.id == order_id,
            Order.user_id == current_user.id
        )
    )
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != OrderStatus.SHIPPED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前订单状态无法确认收货"
        )
    
    order.status = OrderStatus.COMPLETED
    order.delivered_at = datetime.utcnow()
    order.completed_at = datetime.utcnow()
    
    points_earned = int(order.total_amount)
    if points_earned > 0:
        point_transaction = PointTransaction(
            transaction_no=generate_order_no("PT"),
            user_id=current_user.id,
            type="earn",
            status="completed",
            points=points_earned,
            balance_before=current_user.points_balance,
            balance_after=current_user.points_balance + points_earned,
            source="order_complete",
            source_id=str(order.id),
            description=f"订单 {order.order_no} 完成，获得积分奖励"
        )
        db.add(point_transaction)
        
        current_user.points_balance += points_earned
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="确认收货成功",
        data=SuccessResponse()
    )

@router.post("/{order_id}/after-sales", response_model=ResponseModel[AfterSalesResponse])
async def create_after_sales(
    order_id: int,
    request: AfterSalesRequest,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    order_result = await db.execute(
        select(Order).options(
            selectinload(Order.items)
        ).where(
            Order.id == order_id,
            Order.user_id == current_user.id
        )
    )
    order = order_result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status not in [OrderStatus.DELIVERED, OrderStatus.COMPLETED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前订单状态无法申请售后"
        )
    
    order_item = None
    if request.order_item_id:
        for item in order.items:
            if item.id == request.order_item_id:
                order_item = item
                break
        
        if not order_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="订单商品不存在"
            )
    
    refund_amount = request.refund_amount
    if order_item:
        if request.quantity > order_item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="申请数量超过购买数量"
            )
        refund_amount = order_item.unit_price * request.quantity
    
    after_sales = OrderAfterSales(
        order_id=order.id,
        order_item_id=order_item.id if order_item else None,
        after_sales_no=generate_order_no("AS"),
        type=request.type,
        reason=request.reason,
        description=request.description,
        quantity=request.quantity,
        refund_amount=refund_amount,
        images=request.images or [],
        status="pending"
    )
    db.add(after_sales)
    
    order.status = OrderStatus.AFTER_SALES
    
    await db.commit()
    await db.refresh(after_sales)
    
    return ResponseModel(
        success=True,
        code=200,
        message="售后申请已提交",
        data=AfterSalesResponse.model_validate(after_sales)
    )

@router.get("/{order_id}/logistics", response_model=ResponseModel[OrderLogisticsResponse])
async def get_order_logistics(
    order_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(OrderLogistics).join(Order).where(
            Order.id == order_id,
            Order.user_id == current_user.id
        )
    )
    logistics = result.scalar_one_or_none()
    
    if not logistics:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="物流信息不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=OrderLogisticsResponse.model_validate(logistics)
    )
