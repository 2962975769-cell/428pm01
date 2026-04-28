from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_, func, desc
import logging

from app.database import get_async_db
from app.models import (
    Order, OrderItem, OrderStatus, OrderPayment, OrderLogistics, OrderAfterSales,
    Product, ProductSKU, User
)
from app.schemas.order import (
    OrderResponse,
    OrderListResponse,
    OrderItemResponse,
    OrderPaymentResponse,
    OrderLogisticsResponse,
    AfterSalesResponse
)
from app.schemas.common import ResponseModel, SuccessResponse, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/orders", response_model=PaginatedResponse[OrderListResponse])
async def get_orders_admin(
    order_no: Optional[str] = None,
    status: Optional[str] = None,
    user_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    
    query = select(Order)
    
    if order_no:
        query = query.where(Order.order_no.contains(order_no))
    
    if status:
        query = query.where(Order.status == status)
    
    if user_id:
        query = query.where(Order.user_id == user_id)
    
    if start_date:
        try:
            start_dt = datetime.fromisoformat(start_date)
            query = query.where(Order.created_at >= start_dt)
        except:
            pass
    
    if end_date:
        try:
            end_dt = datetime.fromisoformat(end_date)
            query = query.where(Order.created_at <= end_dt)
        except:
            pass
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(Order.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query.options(
        selectinload(Order.items),
        selectinload(Order.user)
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
        if order.user:
            order_dict["username"] = order.user.username
            order_dict["user_nickname"] = order.user.nickname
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

@router.get("/orders/{order_id}", response_model=ResponseModel[OrderResponse])
async def get_order_admin(
    order_id: int,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Order).options(
            selectinload(Order.items),
            selectinload(Order.payments),
            selectinload(Order.logistics),
            selectinload(Order.after_sales),
            selectinload(Order.user)
        ).where(Order.id == order_id)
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

@router.put("/orders/{order_id}/status", response_model=ResponseModel[SuccessResponse])
async def update_order_status_admin(
    order_id: int,
    status: str,
    notes: Optional[str] = None,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    
    result = await db.execute(
        select(Order).where(Order.id == order_id)
    )
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    order.status = status
    
    if status == OrderStatus.PROCESSING:
        pass
    elif status == OrderStatus.SHIPPED:
        order.shipped_at = datetime.utcnow()
    elif status == OrderStatus.DELIVERED:
        order.delivered_at = datetime.utcnow()
    elif status == OrderStatus.COMPLETED:
        order.completed_at = datetime.utcnow()
    elif status == OrderStatus.CANCELLED:
        order.cancelled_at = datetime.utcnow()
    
    if notes:
        order.admin_notes = (order.admin_notes or "") + f"\n[{datetime.utcnow()}] {notes}"
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="订单状态更新成功",
        data=SuccessResponse()
    )

@router.post("/orders/{order_id}/ship", response_model=ResponseModel[SuccessResponse])
async def ship_order_admin(
    order_id: int,
    shipping_company: str,
    tracking_no: str,
    shipping_company_code: Optional[str] = None,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    
    result = await db.execute(
        select(Order).where(Order.id == order_id)
    )
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status not in [OrderStatus.PAID, OrderStatus.PROCESSING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前订单状态无法发货"
        )
    
    existing_logistics = await db.execute(
        select(OrderLogistics).where(OrderLogistics.order_id == order_id)
    )
    logistics = existing_logistics.scalar_one_or_none()
    
    if logistics:
        logistics.shipping_company = shipping_company
        logistics.shipping_company_code = shipping_company_code
        logistics.tracking_no = tracking_no
    else:
        logistics = OrderLogistics(
            order_id=order_id,
            shipping_company=shipping_company,
            shipping_company_code=shipping_company_code,
            tracking_no=tracking_no,
            receiver_address=order.shipping_address
        )
        db.add(logistics)
    
    order.status = OrderStatus.SHIPPED
    order.shipping_company = shipping_company
    order.tracking_no = tracking_no
    order.shipped_at = datetime.utcnow()
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="订单发货成功",
        data=SuccessResponse()
    )

@router.get("/after-sales", response_model=PaginatedResponse[AfterSalesResponse])
async def get_after_sales_admin(
    status: Optional[str] = None,
    type: Optional[str] = None,
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(OrderAfterSales)
    
    if status:
        query = query.where(OrderAfterSales.status == status)
    
    if type:
        query = query.where(OrderAfterSales.type == type)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(OrderAfterSales.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query.options(
        selectinload(OrderAfterSales.order)
    ))
    after_sales = result.scalars().unique().all()
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=[AfterSalesResponse.model_validate(a) for a in after_sales],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.put("/after-sales/{after_sales_id}/process", response_model=ResponseModel[SuccessResponse])
async def process_after_sales_admin(
    after_sales_id: int,
    action: str,
    response: Optional[str] = None,
    refund_amount: Optional[float] = None,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    from decimal import Decimal
    
    result = await db.execute(
        select(OrderAfterSales).options(
            selectinload(OrderAfterSales.order)
        ).where(OrderAfterSales.id == after_sales_id)
    )
    after_sales = result.scalar_one_or_none()
    
    if not after_sales:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="售后申请不存在"
        )
    
    if after_sales.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该售后申请已处理"
        )
    
    if action == "approve":
        after_sales.status = "approved"
        if response:
            after_sales.seller_response = response
        
        if refund_amount:
            after_sales.refund_amount = Decimal(str(refund_amount))
        
        after_sales.refund_completed_at = datetime.utcnow()
        
    elif action == "reject":
        after_sales.status = "rejected"
        if response:
            after_sales.seller_response = response
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的操作"
        )
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="售后处理成功",
        data=SuccessResponse()
    )

@router.get("/statistics", response_model=ResponseModel[dict])
async def get_order_statistics_admin(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime, timedelta
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday = today - timedelta(days=1)
    this_month = today.replace(day=1)
    
    total_orders_result = await db.execute(select(func.count()).select_from(Order))
    total_orders = total_orders_result.scalar() or 0
    
    today_orders_result = await db.execute(
        select(func.count()).select_from(Order).where(Order.created_at >= today)
    )
    today_orders = today_orders_result.scalar() or 0
    
    pending_orders_result = await db.execute(
        select(func.count()).select_from(Order).where(Order.status == OrderStatus.PENDING_PAYMENT)
    )
    pending_orders = pending_orders_result.scalar() or 0
    
    processing_orders_result = await db.execute(
        select(func.count()).select_from(Order).where(Order.status.in_([OrderStatus.PAID, OrderStatus.PROCESSING]))
    )
    processing_orders = processing_orders_result.scalar() or 0
    
    pending_after_sales_result = await db.execute(
        select(func.count()).select_from(OrderAfterSales).where(OrderAfterSales.status == "pending")
    )
    pending_after_sales = pending_after_sales_result.scalar() or 0
    
    today_revenue_result = await db.execute(
        select(func.sum(Order.total_amount)).where(
            Order.created_at >= today,
            Order.status.in_([OrderStatus.PAID, OrderStatus.PROCESSING, OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.COMPLETED])
        )
    )
    today_revenue = today_revenue_result.scalar() or 0
    
    this_month_revenue_result = await db.execute(
        select(func.sum(Order.total_amount)).where(
            Order.created_at >= this_month,
            Order.status.in_([OrderStatus.PAID, OrderStatus.PROCESSING, OrderStatus.SHIPPED, OrderStatus.DELIVERED, OrderStatus.COMPLETED])
        )
    )
    this_month_revenue = this_month_revenue_result.scalar() or 0
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "total_orders": total_orders,
            "today_orders": today_orders,
            "pending_payment": pending_orders,
            "processing": processing_orders,
            "pending_after_sales": pending_after_sales,
            "today_revenue": float(today_revenue) if today_revenue else 0,
            "this_month_revenue": float(this_month_revenue) if this_month_revenue else 0
        }
    )
