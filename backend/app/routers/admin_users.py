from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_, func, desc
import logging

from app.database import get_async_db
from app.models import User, UserRole, UserStatus, AdminUser, AdminRole
from app.schemas.user import UserResponse
from app.schemas.common import ResponseModel, SuccessResponse, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/users", response_model=PaginatedResponse[UserResponse])
async def get_users_admin(
    keyword: Optional[str] = None,
    status: Optional[str] = None,
    role: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    
    query = select(User)
    
    if keyword:
        query = query.where(
            or_(
                User.username.contains(keyword),
                User.email.contains(keyword),
                User.phone.contains(keyword),
                User.nickname.contains(keyword)
            )
        )
    
    if status:
        query = query.where(User.status == status)
    
    if role:
        query = query.where(User.role == role)
    
    if start_date:
        try:
            start_dt = datetime.fromisoformat(start_date)
            query = query.where(User.created_at >= start_dt)
        except:
            pass
    
    if end_date:
        try:
            end_dt = datetime.fromisoformat(end_date)
            query = query.where(User.created_at <= end_dt)
        except:
            pass
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(User.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    users = result.scalars().all()
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=[UserResponse.model_validate(u) for u in users],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.get("/users/{user_id}", response_model=ResponseModel[UserResponse])
async def get_user_admin(
    user_id: int,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=UserResponse.model_validate(user)
    )

@router.put("/users/{user_id}/status", response_model=ResponseModel[SuccessResponse])
async def update_user_status_admin(
    user_id: int,
    status: str,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    if user.role == UserRole.SUPER_ADMIN and not current_admin.is_super_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作超级管理员"
        )
    
    user.status = status
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="用户状态更新成功",
        data=SuccessResponse()
    )

@router.put("/users/{user_id}/adjust-points", response_model=ResponseModel[SuccessResponse])
async def adjust_user_points_admin(
    user_id: int,
    points: int,
    reason: str,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from app.models import Point, PointTransaction
    from app.core.security import generate_order_no
    
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    balance_before = user.points_balance
    balance_after = balance_before + points
    
    if balance_after < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="积分余额不足"
        )
    
    point_result = await db.execute(
        select(Point).where(Point.user_id == user_id)
    )
    point = point_result.scalar_one_or_none()
    
    if not point:
        point = Point(user_id=user_id)
        db.add(point)
    
    transaction_type = "earn" if points > 0 else "spend"
    transaction = PointTransaction(
        transaction_no=generate_order_no("PT"),
        user_id=user_id,
        type=transaction_type,
        status="completed",
        points=abs(points),
        balance_before=balance_before,
        balance_after=balance_after,
        source="admin_adjust",
        description=reason
    )
    db.add(transaction)
    
    user.points_balance = balance_after
    
    if points > 0:
        point.total_earned += points
    else:
        point.total_spent += abs(points)
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="积分调整成功",
        data=SuccessResponse()
    )

@router.get("/statistics", response_model=ResponseModel[dict])
async def get_user_statistics_admin(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime, timedelta
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday = today - timedelta(days=1)
    this_month = today.replace(day=1)
    last_month = (this_month - timedelta(days=1)).replace(day=1)
    
    total_users_result = await db.execute(select(func.count()).select_from(User))
    total_users = total_users_result.scalar() or 0
    
    today_users_result = await db.execute(
        select(func.count()).select_from(User).where(User.created_at >= today)
    )
    today_users = today_users_result.scalar() or 0
    
    yesterday_users_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.created_at >= yesterday,
            User.created_at < today
        )
    )
    yesterday_users = yesterday_users_result.scalar() or 0
    
    this_month_users_result = await db.execute(
        select(func.count()).select_from(User).where(User.created_at >= this_month)
    )
    this_month_users = this_month_users_result.scalar() or 0
    
    last_month_users_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.created_at >= last_month,
            User.created_at < this_month
        )
    )
    last_month_users = last_month_users_result.scalar() or 0
    
    active_users_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.status == UserStatus.ACTIVE,
            User.last_login_at >= today - timedelta(days=30)
        )
    )
    active_users = active_users_result.scalar() or 0
    
    vip_users_result = await db.execute(
        select(func.count()).select_from(User).where(
            User.membership_level_id != None
        )
    )
    vip_users = vip_users_result.scalar() or 0
    
    total_points_result = await db.execute(
        select(func.sum(User.points_balance)).select_from(User)
    )
    total_points = total_points_result.scalar() or 0
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "total_users": total_users,
            "today_new": today_users,
            "yesterday_new": yesterday_users,
            "this_month_new": this_month_users,
            "last_month_new": last_month_users,
            "active_users": active_users,
            "vip_users": vip_users,
            "total_points": total_points
        }
    )
