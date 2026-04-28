from typing import Optional, List
from datetime import datetime, date, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_, func
import logging

from app.database import get_async_db
from app.models import Subscription, SubscriptionPlan, SubscriptionStatus, Pet
from app.schemas.subscription import (
    SubscriptionResponse,
    SubscriptionCreate,
    SubscriptionPlanResponse
)
from app.schemas.common import ResponseModel, SuccessResponse, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_active_user
from app.core.security import generate_order_no

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/plans", response_model=ResponseModel[List[SubscriptionPlanResponse]])
async def get_subscription_plans(
    pet_type: Optional[str] = None,
    db: AsyncSession = Depends(get_async_db)
):
    query = select(SubscriptionPlan).where(SubscriptionPlan.is_active == True)
    
    if pet_type:
        query = query.where(SubscriptionPlan.suitable_pet_types.contains([pet_type]))
    
    query = query.order_by(SubscriptionPlan.sort_order.asc())
    
    result = await db.execute(query)
    plans = result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[SubscriptionPlanResponse.model_validate(plan) for plan in plans]
    )

@router.get("/plans/{plan_id}", response_model=ResponseModel[SubscriptionPlanResponse])
async def get_subscription_plan(
    plan_id: int,
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(SubscriptionPlan).where(
            SubscriptionPlan.id == plan_id,
            SubscriptionPlan.is_active == True
        )
    )
    plan = result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订阅计划不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=SubscriptionPlanResponse.model_validate(plan)
    )

@router.get("/", response_model=PaginatedResponse[SubscriptionResponse])
async def get_subscriptions(
    status: Optional[str] = None,
    pagination: PaginationParams = Depends(),
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(Subscription).where(Subscription.user_id == current_user.id)
    
    if status:
        query = query.where(Subscription.status == status)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(Subscription.created_at.desc())
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    subscriptions = result.scalars().all()
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=[SubscriptionResponse.model_validate(sub) for sub in subscriptions],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.get("/{subscription_id}", response_model=ResponseModel[SubscriptionResponse])
async def get_subscription(
    subscription_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Subscription).where(
            Subscription.id == subscription_id,
            Subscription.user_id == current_user.id
        )
    )
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订阅不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=SubscriptionResponse.model_validate(subscription)
    )

@router.post("/", response_model=ResponseModel[SubscriptionResponse])
async def create_subscription(
    subscription_data: SubscriptionCreate,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    plan_result = await db.execute(
        select(SubscriptionPlan).where(
            SubscriptionPlan.id == subscription_data.plan_id,
            SubscriptionPlan.is_active == True
        )
    )
    plan = plan_result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订阅计划不存在"
        )
    
    if subscription_data.pet_id:
        pet_result = await db.execute(
            select(Pet).where(
                Pet.id == subscription_data.pet_id,
                Pet.user_id == current_user.id
            )
        )
        pet = pet_result.scalar_one_or_none()
        
        if not pet:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="宠物不存在"
            )
    
    today = date.today()
    next_delivery = today + timedelta(days=subscription_data.cycle_days or 30)
    
    total_cycles = subscription_data.total_cycles or 12
    total_amount = plan.price * total_cycles
    
    if plan.discount_percent:
        total_amount = total_amount * (1 - plan.discount_percent / 100)
    
    subscription = Subscription(
        subscription_no=generate_order_no("SUB"),
        user_id=current_user.id,
        plan_id=plan.id,
        pet_id=subscription_data.pet_id,
        status=SubscriptionStatus.ACTIVE,
        start_date=today,
        next_delivery_date=next_delivery,
        end_date=today + timedelta(days=(total_cycles * (subscription_data.cycle_days or 30))),
        total_cycles=total_cycles,
        completed_cycles=0,
        remaining_cycles=total_cycles,
        total_amount=total_amount,
        paid_amount=0,
        shipping_address_id=subscription_data.address_id,
        custom_products=subscription_data.custom_products or []
    )
    db.add(subscription)
    await db.commit()
    await db.refresh(subscription)
    
    return ResponseModel(
        success=True,
        code=200,
        message="订阅创建成功",
        data=SubscriptionResponse.model_validate(subscription)
    )

@router.post("/{subscription_id}/pause", response_model=ResponseModel[SuccessResponse])
async def pause_subscription(
    subscription_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Subscription).where(
            Subscription.id == subscription_id,
            Subscription.user_id == current_user.id
        )
    )
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订阅不存在"
        )
    
    if subscription.status != SubscriptionStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前订阅状态无法暂停"
        )
    
    subscription.status = SubscriptionStatus.PAUSED
    subscription.paused_at = datetime.utcnow()
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="订阅已暂停",
        data=SuccessResponse()
    )

@router.post("/{subscription_id}/resume", response_model=ResponseModel[SuccessResponse])
async def resume_subscription(
    subscription_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Subscription).where(
            Subscription.id == subscription_id,
            Subscription.user_id == current_user.id
        )
    )
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订阅不存在"
        )
    
    if subscription.status != SubscriptionStatus.PAUSED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前订阅状态无法恢复"
        )
    
    subscription.status = SubscriptionStatus.ACTIVE
    subscription.paused_at = None
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="订阅已恢复",
        data=SuccessResponse()
    )

@router.post("/{subscription_id}/cancel", response_model=ResponseModel[SuccessResponse])
async def cancel_subscription(
    subscription_id: int,
    cancel_reason: Optional[str] = None,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Subscription).where(
            Subscription.id == subscription_id,
            Subscription.user_id == current_user.id
        )
    )
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订阅不存在"
        )
    
    if subscription.status in [SubscriptionStatus.CANCELLED, SubscriptionStatus.EXPIRED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前订阅状态无法取消"
        )
    
    subscription.status = SubscriptionStatus.CANCELLED
    subscription.cancelled_at = datetime.utcnow()
    subscription.cancel_reason = cancel_reason
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="订阅已取消",
        data=SuccessResponse()
    )
