from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
import logging

from app.database import get_async_db
from app.models import User, Point, PointTransaction, MembershipLevel, MembershipBenefit
from app.schemas.user import UserUpdate, UserResponse, PasswordChangeRequest
from app.schemas.common import ResponseModel, SuccessResponse, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_active_user
from app.core.security import get_password_hash, verify_password

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/me", response_model=ResponseModel[UserResponse])
async def get_current_user(
    current_user: User = Depends(get_current_active_user)
):
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=UserResponse.model_validate(current_user)
    )

@router.put("/me", response_model=ResponseModel[UserResponse])
async def update_current_user(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    update_data = user_data.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(current_user, key, value)
    
    await db.commit()
    await db.refresh(current_user)
    
    return ResponseModel(
        success=True,
        code=200,
        message="更新成功",
        data=UserResponse.model_validate(current_user)
    )

@router.post("/change-password", response_model=ResponseModel[SuccessResponse])
async def change_password(
    request: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    if not verify_password(request.old_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="原密码错误"
        )
    
    current_user.password_hash = get_password_hash(request.new_password)
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="密码修改成功",
        data=SuccessResponse()
    )

@router.get("/points", response_model=ResponseModel[dict])
async def get_user_points(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    point_result = await db.execute(
        select(Point).where(Point.user_id == current_user.id)
    )
    point = point_result.scalar_one_or_none()
    
    if not point:
        point = Point(user_id=current_user.id)
        db.add(point)
        await db.commit()
        await db.refresh(point)
    
    membership_level = None
    if current_user.membership_level_id:
        level_result = await db.execute(
            select(MembershipLevel).where(MembershipLevel.id == current_user.membership_level_id)
        )
        membership_level = level_result.scalar_one_or_none()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "points_balance": current_user.points_balance,
            "total_earned": point.total_earned if point else 0,
            "total_spent": point.total_spent if point else 0,
            "total_expired": point.total_expired if point else 0,
            "membership_level": {
                "id": membership_level.id if membership_level else None,
                "name": membership_level.name if membership_level else None,
                "level": membership_level.level if membership_level else 0,
                "discount_percent": membership_level.discount_percent if membership_level else 0,
                "point_multiplier": float(membership_level.point_multiplier) if membership_level else 1.0
            } if membership_level else None
        }
    )

@router.get("/points/transactions", response_model=PaginatedResponse[dict])
async def get_point_transactions(
    pagination: PaginationParams = Depends(),
    transaction_type: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    from sqlalchemy import func, desc
    
    query = select(PointTransaction).where(PointTransaction.user_id == current_user.id)
    
    if transaction_type:
        query = query.where(PointTransaction.type == transaction_type)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(PointTransaction.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    transactions = result.scalars().all()
    
    transaction_responses = [
        {
            "id": t.id,
            "transaction_no": t.transaction_no,
            "type": t.type,
            "status": t.status,
            "points": t.points,
            "balance_before": t.balance_before,
            "balance_after": t.balance_after,
            "source": t.source,
            "description": t.description,
            "created_at": t.created_at
        }
        for t in transactions
    ]
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=transaction_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.get("/membership", response_model=ResponseModel[dict])
async def get_user_membership(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    level_result = await db.execute(
        select(MembershipLevel).order_by(MembershipLevel.level.asc())
    )
    all_levels = level_result.scalars().all()
    
    current_level = None
    if current_user.membership_level_id:
        level_result = await db.execute(
            select(MembershipLevel).where(MembershipLevel.id == current_user.membership_level_id)
        )
        current_level = level_result.scalar_one_or_none()
    
    next_level = None
    for level in all_levels:
        if current_level and level.level > current_level.level:
            next_level = level
            break
    
    benefits = []
    if current_level:
        benefit_result = await db.execute(
            select(MembershipBenefit).where(
                MembershipBenefit.membership_level_id == current_level.id,
                MembershipBenefit.is_active == True
            )
        )
        benefits = benefit_result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "current_level": {
                "id": current_level.id,
                "name": current_level.name,
                "name_en": current_level.name_en,
                "level": current_level.level,
                "min_points": current_level.min_points,
                "max_points": current_level.max_points,
                "icon": current_level.icon,
                "color": current_level.color,
                "discount_percent": current_level.discount_percent,
                "point_multiplier": float(current_level.point_multiplier),
                "shipping_free_threshold": float(current_level.shipping_free_threshold) if current_level.shipping_free_threshold else None
            } if current_level else None,
            "next_level": {
                "id": next_level.id,
                "name": next_level.name,
                "level": next_level.level,
                "min_points": next_level.min_points,
                "required_points": next_level.min_points - current_user.points_balance if current_user.points_balance < next_level.min_points else 0
            } if next_level else None,
            "benefits": [
                {
                    "id": b.id,
                    "name": b.name,
                    "description": b.description,
                    "benefit_type": b.benefit_type,
                    "benefit_value": b.benefit_value
                }
                for b in benefits
            ],
            "current_points": current_user.points_balance
        }
    )

@router.put("/preferences/language", response_model=ResponseModel[SuccessResponse])
async def update_language_preference(
    language: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    current_user.preferred_language = language
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="语言偏好更新成功",
        data=SuccessResponse()
    )
