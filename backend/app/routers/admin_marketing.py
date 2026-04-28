from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func, desc
import logging

from app.database import get_async_db
from app.models import Coupon, Promotion, DiscountCode, CouponUsage
from app.schemas.common import ResponseModel, SuccessResponse, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/coupons", response_model=PaginatedResponse[dict])
async def get_coupons_admin(
    status: Optional[str] = None,
    type: Optional[str] = None,
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(Coupon)
    
    if status:
        query = query.where(Coupon.status == status)
    
    if type:
        query = query.where(Coupon.type == type)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(Coupon.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    coupons = result.scalars().all()
    
    coupon_responses = []
    for coupon in coupons:
        coupon_responses.append({
            "id": coupon.id,
            "coupon_code": coupon.coupon_code,
            "name": coupon.name,
            "type": coupon.type,
            "discount_amount": float(coupon.discount_amount) if coupon.discount_amount else None,
            "discount_percent": coupon.discount_percent,
            "max_discount_amount": float(coupon.max_discount_amount) if coupon.max_discount_amount else None,
            "min_order_amount": float(coupon.min_order_amount) if coupon.min_order_amount else None,
            "total_quantity": coupon.total_quantity,
            "used_quantity": coupon.used_quantity,
            "per_user_limit": coupon.per_user_limit,
            "start_time": coupon.start_time,
            "end_time": coupon.end_time,
            "is_public": coupon.is_public,
            "is_new_user_only": coupon.is_new_user_only,
            "status": coupon.status,
            "created_at": coupon.created_at
        })
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=coupon_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.post("/coupons", response_model=ResponseModel[dict])
async def create_coupon_admin(
    coupon_data: dict,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    from decimal import Decimal
    import secrets
    import string
    
    existing = await db.execute(
        select(Coupon).where(Coupon.coupon_code == coupon_data.get("coupon_code"))
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="优惠券代码已存在"
        )
    
    if not coupon_data.get("coupon_code"):
        coupon_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(10))
        coupon_data["coupon_code"] = coupon_code
    
    coupon = Coupon(
        coupon_code=coupon_data["coupon_code"],
        name=coupon_data["name"],
        name_en=coupon_data.get("name_en"),
        description=coupon_data.get("description"),
        type=coupon_data.get("type", "fixed_amount"),
        discount_amount=Decimal(str(coupon_data["discount_amount"])) if coupon_data.get("discount_amount") else None,
        discount_percent=coupon_data.get("discount_percent"),
        max_discount_amount=Decimal(str(coupon_data["max_discount_amount"])) if coupon_data.get("max_discount_amount") else None,
        min_order_amount=Decimal(str(coupon_data["min_order_amount"])) if coupon_data.get("min_order_amount") else None,
        applicable_products=coupon_data.get("applicable_products", []),
        excluded_products=coupon_data.get("excluded_products", []),
        applicable_categories=coupon_data.get("applicable_categories", []),
        applicable_user_levels=coupon_data.get("applicable_user_levels", []),
        start_time=datetime.fromisoformat(coupon_data["start_time"]) if coupon_data.get("start_time") else datetime.utcnow(),
        end_time=datetime.fromisoformat(coupon_data["end_time"]) if coupon_data.get("end_time") else None,
        total_quantity=coupon_data.get("total_quantity", 0),
        used_quantity=0,
        per_user_limit=coupon_data.get("per_user_limit", 1),
        is_public=coupon_data.get("is_public", True),
        is_new_user_only=coupon_data.get("is_new_user_only", False),
        status=coupon_data.get("status", "active")
    )
    db.add(coupon)
    await db.commit()
    await db.refresh(coupon)
    
    return ResponseModel(
        success=True,
        code=200,
        message="优惠券创建成功",
        data={
            "id": coupon.id,
            "coupon_code": coupon.coupon_code,
            "name": coupon.name
        }
    )

@router.put("/coupons/{coupon_id}", response_model=ResponseModel[SuccessResponse])
async def update_coupon_admin(
    coupon_id: int,
    coupon_data: dict,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Coupon).where(Coupon.id == coupon_id)
    )
    coupon = result.scalar_one_or_none()
    
    if not coupon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="优惠券不存在"
        )
    
    for key, value in coupon_data.items():
        if hasattr(coupon, key):
            setattr(coupon, key, value)
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="优惠券更新成功",
        data=SuccessResponse()
    )

@router.delete("/coupons/{coupon_id}", response_model=ResponseModel[SuccessResponse])
async def delete_coupon_admin(
    coupon_id: int,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Coupon).where(Coupon.id == coupon_id)
    )
    coupon = result.scalar_one_or_none()
    
    if not coupon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="优惠券不存在"
        )
    
    coupon.status = "inactive"
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="优惠券已停用",
        data=SuccessResponse()
    )

@router.get("/promotions", response_model=PaginatedResponse[dict])
async def get_promotions_admin(
    status: Optional[str] = None,
    type: Optional[str] = None,
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(Promotion)
    
    if status:
        query = query.where(Promotion.status == status)
    
    if type:
        query = query.where(Promotion.type == type)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(Promotion.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    promotions = result.scalars().all()
    
    promotion_responses = []
    for promotion in promotions:
        promotion_responses.append({
            "id": promotion.id,
            "promotion_no": promotion.promotion_no,
            "name": promotion.name,
            "type": promotion.type,
            "config": promotion.config,
            "start_time": promotion.start_time,
            "end_time": promotion.end_time,
            "usage_limit": promotion.usage_limit,
            "usage_count": promotion.usage_count,
            "per_user_limit": promotion.per_user_limit,
            "min_order_amount": float(promotion.min_order_amount) if promotion.min_order_amount else None,
            "status": promotion.status,
            "is_featured": promotion.is_featured,
            "created_at": promotion.created_at
        })
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=promotion_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.post("/promotions", response_model=ResponseModel[dict])
async def create_promotion_admin(
    promotion_data: dict,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    from decimal import Decimal
    from app.core.security import generate_order_no
    
    promotion = Promotion(
        promotion_no=generate_order_no("PRO"),
        name=promotion_data["name"],
        name_en=promotion_data.get("name_en"),
        description=promotion_data.get("description"),
        type=promotion_data["type"],
        config=promotion_data.get("config", {}),
        applicable_products=promotion_data.get("applicable_products", []),
        excluded_products=promotion_data.get("excluded_products", []),
        applicable_categories=promotion_data.get("applicable_categories", []),
        applicable_brands=promotion_data.get("applicable_brands", []),
        applicable_user_levels=promotion_data.get("applicable_user_levels", []),
        start_time=datetime.fromisoformat(promotion_data["start_time"]) if promotion_data.get("start_time") else datetime.utcnow(),
        end_time=datetime.fromisoformat(promotion_data["end_time"]) if promotion_data.get("end_time") else None,
        usage_limit=promotion_data.get("usage_limit"),
        usage_count=0,
        per_user_limit=promotion_data.get("per_user_limit", 1),
        min_order_amount=Decimal(str(promotion_data["min_order_amount"])) if promotion_data.get("min_order_amount") else None,
        status=promotion_data.get("status", "draft"),
        is_featured=promotion_data.get("is_featured", False),
        banner_image=promotion_data.get("banner_image")
    )
    db.add(promotion)
    await db.commit()
    await db.refresh(promotion)
    
    return ResponseModel(
        success=True,
        code=200,
        message="促销活动创建成功",
        data={
            "id": promotion.id,
            "promotion_no": promotion.promotion_no,
            "name": promotion.name
        }
    )

@router.get("/discount-codes", response_model=PaginatedResponse[dict])
async def get_discount_codes_admin(
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    count_query = select(func.count()).select_from(DiscountCode)
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = select(DiscountCode).order_by(desc(DiscountCode.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    discount_codes = result.scalars().all()
    
    code_responses = []
    for code in discount_codes:
        code_responses.append({
            "id": code.id,
            "code": code.code,
            "name": code.name,
            "description": code.description,
            "discount_type": code.discount_type,
            "discount_value": float(code.discount_value),
            "min_order_amount": float(code.min_order_amount) if code.min_order_amount else None,
            "total_uses": code.total_uses,
            "max_uses": code.max_uses,
            "per_user_limit": code.per_user_limit,
            "start_time": code.start_time,
            "end_time": code.end_time,
            "is_active": code.is_active,
            "created_at": code.created_at
        })
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=code_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.get("/statistics", response_model=ResponseModel[dict])
async def get_marketing_statistics_admin(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime, timedelta
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    total_coupons_result = await db.execute(
        select(func.count()).select_from(Coupon)
    )
    total_coupons = total_coupons_result.scalar() or 0
    
    active_coupons_result = await db.execute(
        select(func.count()).select_from(Coupon).where(Coupon.status == "active")
    )
    active_coupons = active_coupons_result.scalar() or 0
    
    total_used_coupons_result = await db.execute(
        select(func.sum(Coupon.used_quantity)).select_from(Coupon)
    )
    total_used_coupons = total_used_coupons_result.scalar() or 0
    
    total_promotions_result = await db.execute(
        select(func.count()).select_from(Promotion)
    )
    total_promotions = total_promotions_result.scalar() or 0
    
    active_promotions_result = await db.execute(
        select(func.count()).select_from(Promotion).where(Promotion.status == "active")
    )
    active_promotions = active_promotions_result.scalar() or 0
    
    total_discount_codes_result = await db.execute(
        select(func.count()).select_from(DiscountCode)
    )
    total_discount_codes = total_discount_codes_result.scalar() or 0
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "total_coupons": total_coupons,
            "active_coupons": active_coupons,
            "total_used_coupons": total_used_coupons,
            "total_promotions": total_promotions,
            "active_promotions": active_promotions,
            "total_discount_codes": total_discount_codes
        }
    )
