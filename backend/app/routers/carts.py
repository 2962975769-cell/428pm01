from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_
from sqlalchemy.orm import selectinload
from decimal import Decimal
import logging

from app.database import get_async_db
from app.models import Cart, CartItem, Product, ProductSKU, ProductStatus
from app.schemas.cart import (
    CartResponse,
    CartItemResponse,
    AddToCartRequest,
    UpdateCartRequest
)
from app.schemas.common import ResponseModel, SuccessResponse
from app.core.dependencies import get_current_active_user
from app.models.recommendation import UserBehavior

logger = logging.getLogger(__name__)

router = APIRouter()

async def get_or_create_cart(db: AsyncSession, user_id: int) -> Cart:
    result = await db.execute(
        select(Cart).where(Cart.user_id == user_id)
    )
    cart = result.scalar_one_or_none()
    
    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        await db.commit()
        await db.refresh(cart)
    
    return cart

async def record_cart_behavior(db: AsyncSession, user_id: int, product_id: int, behavior_type: str):
    behavior = UserBehavior(
        user_id=user_id,
        product_id=product_id,
        behavior_type=behavior_type
    )
    db.add(behavior)
    await db.commit()

async def update_cart_totals(db: AsyncSession, cart: Cart):
    items_result = await db.execute(
        select(CartItem).where(CartItem.cart_id == cart.id)
    )
    items = items_result.scalars().all()
    
    total_quantity = sum(item.quantity for item in items)
    total_amount = sum(item.total_price for item in items)
    
    cart.total_quantity = total_quantity
    cart.total_amount = total_amount
    await db.commit()

@router.get("/", response_model=ResponseModel[CartResponse])
async def get_cart(
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    cart = await get_or_create_cart(db, current_user.id)
    
    result = await db.execute(
        select(CartItem).options(
            selectinload(CartItem.product)
        ).where(CartItem.cart_id == cart.id)
    )
    items = result.scalars().unique().all()
    
    item_responses = []
    for item in items:
        item_dict = CartItemResponse.model_validate(item).model_dump()
        if item.product:
            item_dict["product_name"] = item.product.name
            item_dict["product_image"] = item.product.main_image
            item_dict["product_slug"] = item.product.slug
        item_responses.append(CartItemResponse(**item_dict))
    
    await update_cart_totals(db, cart)
    
    cart_response = CartResponse(
        id=cart.id,
        user_id=cart.user_id,
        total_quantity=cart.total_quantity,
        total_amount=cart.total_amount,
        items=item_responses,
        created_at=cart.created_at,
        updated_at=cart.updated_at
    )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=cart_response
    )

@router.post("/add", response_model=ResponseModel[CartItemResponse])
async def add_to_cart(
    request: AddToCartRequest,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    product_result = await db.execute(
        select(Product).where(
            Product.id == request.product_id,
            Product.status == ProductStatus.ACTIVE
        )
    )
    product = product_result.scalar_one_or_none()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在或已下架"
        )
    
    if request.sku_id:
        sku_result = await db.execute(
            select(ProductSKU).where(
                ProductSKU.id == request.sku_id,
                ProductSKU.product_id == product.id,
                ProductSKU.is_active == True
            )
        )
        sku = sku_result.scalar_one_or_none()
        
        if not sku:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="商品规格不存在"
            )
        
        if sku.stock_quantity < request.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="库存不足"
            )
        
        unit_price = sku.sale_price or sku.price
    else:
        if product.stock_quantity < request.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="库存不足"
            )
        
        unit_price = product.sale_price or product.base_price
        sku = None
    
    cart = await get_or_create_cart(db, current_user.id)
    
    existing_item_result = await db.execute(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.product_id == product.id,
            CartItem.sku_id == request.sku_id
        )
    )
    existing_item = existing_item_result.scalar_one_or_none()
    
    if existing_item:
        new_quantity = existing_item.quantity + request.quantity
        
        if request.sku_id and sku:
            if sku.stock_quantity < new_quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="库存不足"
                )
        else:
            if product.stock_quantity < new_quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="库存不足"
                )
        
        existing_item.quantity = new_quantity
        existing_item.total_price = unit_price * new_quantity
        await db.commit()
        await db.refresh(existing_item)
        cart_item = existing_item
    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product.id,
            sku_id=request.sku_id,
            quantity=request.quantity,
            unit_price=unit_price,
            total_price=unit_price * request.quantity,
            selected_attributes=request.selected_attributes or {}
        )
        db.add(cart_item)
        await db.commit()
        await db.refresh(cart_item)
    
    await update_cart_totals(db, cart)
    await record_cart_behavior(db, current_user.id, product.id, "add_to_cart")
    
    item_response = CartItemResponse.model_validate(cart_item)
    item_response.product_name = product.name
    item_response.product_image = product.main_image
    item_response.product_slug = product.slug
    
    return ResponseModel(
        success=True,
        code=200,
        message="添加成功",
        data=item_response
    )

@router.put("/items/{item_id}", response_model=ResponseModel[CartItemResponse])
async def update_cart_item(
    item_id: int,
    request: UpdateCartRequest,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    cart = await get_or_create_cart(db, current_user.id)
    
    item_result = await db.execute(
        select(CartItem).options(
            selectinload(CartItem.product)
        ).where(
            CartItem.id == item_id,
            CartItem.cart_id == cart.id
        )
    )
    item = item_result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="购物车项不存在"
        )
    
    if request.quantity is not None:
        if request.quantity <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="数量必须大于0"
            )
        
        product = item.product
        if item.sku_id:
            sku_result = await db.execute(
                select(ProductSKU).where(ProductSKU.id == item.sku_id)
            )
            sku = sku_result.scalar_one_or_none()
            if sku and sku.stock_quantity < request.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="库存不足"
                )
        else:
            if product and product.stock_quantity < request.quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="库存不足"
                )
        
        item.quantity = request.quantity
        item.total_price = item.unit_price * request.quantity
    
    if request.is_selected is not None:
        item.is_selected = request.is_selected
    
    await db.commit()
    await db.refresh(item)
    await update_cart_totals(db, cart)
    
    item_response = CartItemResponse.model_validate(item)
    if item.product:
        item_response.product_name = item.product.name
        item_response.product_image = item.product.main_image
        item_response.product_slug = item.product.slug
    
    return ResponseModel(
        success=True,
        code=200,
        message="更新成功",
        data=item_response
    )

@router.delete("/items/{item_id}", response_model=ResponseModel[SuccessResponse])
async def remove_cart_item(
    item_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    cart = await get_or_create_cart(db, current_user.id)
    
    item_result = await db.execute(
        select(CartItem).where(
            CartItem.id == item_id,
            CartItem.cart_id == cart.id
        )
    )
    item = item_result.scalar_one_or_none()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="购物车项不存在"
        )
    
    await db.delete(item)
    await db.commit()
    await update_cart_totals(db, cart)
    
    await record_cart_behavior(db, current_user.id, item.product_id, "remove_from_cart")
    
    return ResponseModel(
        success=True,
        code=200,
        message="删除成功",
        data=SuccessResponse()
    )

@router.delete("/clear", response_model=ResponseModel[SuccessResponse])
async def clear_cart(
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    cart = await get_or_create_cart(db, current_user.id)
    
    await db.execute(
        delete(CartItem).where(CartItem.cart_id == cart.id)
    )
    await db.commit()
    
    cart.total_quantity = 0
    cart.total_amount = 0
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="清空成功",
        data=SuccessResponse()
    )

@router.get("/count", response_model=ResponseModel[dict])
async def get_cart_count(
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    cart = await get_or_create_cart(db, current_user.id)
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "total_quantity": cart.total_quantity,
            "total_amount": float(cart.total_amount)
        }
    )
