from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
import logging

from app.database import get_async_db
from app.models import RiskLog, RiskRule, RiskLevel, RiskStatus
from app.schemas.common import ResponseModel, SuccessResponse, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_admin_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/logs", response_model=PaginatedResponse[dict])
async def get_risk_logs(
    risk_level: Optional[str] = None,
    status: Optional[str] = None,
    risk_type: Optional[str] = None,
    user_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    
    query = select(RiskLog)
    
    if risk_level:
        query = query.where(RiskLog.risk_level == risk_level)
    
    if status:
        query = query.where(RiskLog.status == status)
    
    if risk_type:
        query = query.where(RiskLog.risk_type == risk_type)
    
    if user_id:
        query = query.where(RiskLog.user_id == user_id)
    
    if start_date:
        try:
            start_dt = datetime.fromisoformat(start_date)
            query = query.where(RiskLog.created_at >= start_dt)
        except:
            pass
    
    if end_date:
        try:
            end_dt = datetime.fromisoformat(end_date)
            query = query.where(RiskLog.created_at <= end_dt)
        except:
            pass
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(RiskLog.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    log_responses = []
    for log in logs:
        log_responses.append({
            "id": log.id,
            "log_no": log.log_no,
            "user_id": log.user_id,
            "admin_id": log.admin_id,
            "rule_id": log.rule_id,
            "risk_type": log.risk_type,
            "risk_level": log.risk_level,
            "target_type": log.target_type,
            "target_id": log.target_id,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "device_info": log.device_info,
            "request_data": log.request_data,
            "response_data": log.response_data,
            "description": log.description,
            "status": log.status,
            "reviewer_id": log.reviewer_id,
            "review_notes": log.review_notes,
            "reviewed_at": log.reviewed_at,
            "created_at": log.created_at
        })
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=log_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.get("/logs/{log_id}", response_model=ResponseModel[dict])
async def get_risk_log(
    log_id: int,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(RiskLog).where(RiskLog.id == log_id)
    )
    log = result.scalar_one_or_none()
    
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="风险日志不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "id": log.id,
            "log_no": log.log_no,
            "user_id": log.user_id,
            "admin_id": log.admin_id,
            "rule_id": log.rule_id,
            "risk_type": log.risk_type,
            "risk_level": log.risk_level,
            "target_type": log.target_type,
            "target_id": log.target_id,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "device_info": log.device_info,
            "request_data": log.request_data,
            "response_data": log.response_data,
            "description": log.description,
            "status": log.status,
            "reviewer_id": log.reviewer_id,
            "review_notes": log.review_notes,
            "reviewed_at": log.reviewed_at,
            "created_at": log.created_at
        }
    )

@router.put("/logs/{log_id}/process", response_model=ResponseModel[SuccessResponse])
async def process_risk_log(
    log_id: int,
    action: str,
    notes: Optional[str] = None,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime
    
    result = await db.execute(
        select(RiskLog).where(RiskLog.id == log_id)
    )
    log = result.scalar_one_or_none()
    
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="风险日志不存在"
        )
    
    if log.status != RiskStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该风险日志已处理"
        )
    
    if action == "clear":
        log.status = RiskStatus.CLEARED
    elif action == "block":
        log.status = RiskStatus.BLOCKED
    elif action == "review":
        log.status = RiskStatus.REVIEWED
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的处理操作"
        )
    
    log.reviewer_id = current_admin.id
    log.review_notes = notes
    log.reviewed_at = datetime.utcnow()
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="风险日志处理成功",
        data=SuccessResponse()
    )

@router.get("/rules", response_model=PaginatedResponse[dict])
async def get_risk_rules(
    rule_type: Optional[str] = None,
    risk_level: Optional[str] = None,
    is_active: Optional[bool] = None,
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(RiskRule)
    
    if rule_type:
        query = query.where(RiskRule.rule_type == rule_type)
    
    if risk_level:
        query = query.where(RiskRule.risk_level == risk_level)
    
    if is_active is not None:
        query = query.where(RiskRule.is_active == is_active)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(RiskRule.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query)
    rules = result.scalars().all()
    
    rule_responses = []
    for rule in rules:
        rule_responses.append({
            "id": rule.id,
            "name": rule.name,
            "name_en": rule.name_en,
            "code": rule.code,
            "description": rule.description,
            "rule_type": rule.rule_type,
            "conditions": rule.conditions,
            "actions": rule.actions,
            "risk_level": rule.risk_level,
            "threshold_value": float(rule.threshold_value) if rule.threshold_value else None,
            "threshold_unit": rule.threshold_unit,
            "time_window_minutes": rule.time_window_minutes,
            "is_active": rule.is_active,
            "created_at": rule.created_at,
            "updated_at": rule.updated_at
        })
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=rule_responses,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.post("/rules", response_model=ResponseModel[dict])
async def create_risk_rule(
    rule_data: dict,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from decimal import Decimal
    
    existing = await db.execute(
        select(RiskRule).where(RiskRule.code == rule_data.get("code"))
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="规则代码已存在"
        )
    
    rule = RiskRule(
        name=rule_data["name"],
        name_en=rule_data.get("name_en"),
        code=rule_data["code"],
        description=rule_data.get("description"),
        rule_type=rule_data["rule_type"],
        conditions=rule_data.get("conditions", {}),
        actions=rule_data.get("actions", []),
        risk_level=rule_data.get("risk_level", RiskLevel.MEDIUM),
        threshold_value=Decimal(str(rule_data["threshold_value"])) if rule_data.get("threshold_value") else None,
        threshold_unit=rule_data.get("threshold_unit"),
        time_window_minutes=rule_data.get("time_window_minutes"),
        is_active=rule_data.get("is_active", True)
    )
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    
    return ResponseModel(
        success=True,
        code=200,
        message="风险规则创建成功",
        data={
            "id": rule.id,
            "name": rule.name,
            "code": rule.code
        }
    )

@router.put("/rules/{rule_id}", response_model=ResponseModel[SuccessResponse])
async def update_risk_rule(
    rule_id: int,
    rule_data: dict,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from decimal import Decimal
    
    result = await db.execute(
        select(RiskRule).where(RiskRule.id == rule_id)
    )
    rule = result.scalar_one_or_none()
    
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="风险规则不存在"
        )
    
    for key, value in rule_data.items():
        if key == "threshold_value" and value:
            value = Decimal(str(value))
        if hasattr(rule, key):
            setattr(rule, key, value)
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="风险规则更新成功",
        data=SuccessResponse()
    )

@router.get("/statistics", response_model=ResponseModel[dict])
async def get_risk_statistics(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime, timedelta
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    total_logs_result = await db.execute(
        select(func.count()).select_from(RiskLog)
    )
    total_logs = total_logs_result.scalar() or 0
    
    today_logs_result = await db.execute(
        select(func.count()).select_from(RiskLog).where(RiskLog.created_at >= today)
    )
    today_logs = today_logs_result.scalar() or 0
    
    pending_logs_result = await db.execute(
        select(func.count()).select_from(RiskLog).where(RiskLog.status == RiskStatus.PENDING)
    )
    pending_logs = pending_logs_result.scalar() or 0
    
    critical_logs_result = await db.execute(
        select(func.count()).select_from(RiskLog).where(
            RiskLog.risk_level == RiskLevel.CRITICAL,
            RiskLog.status == RiskStatus.PENDING
        )
    )
    critical_logs = critical_logs_result.scalar() or 0
    
    high_logs_result = await db.execute(
        select(func.count()).select_from(RiskLog).where(
            RiskLog.risk_level == RiskLevel.HIGH,
            RiskLog.status == RiskStatus.PENDING
        )
    )
    high_logs = high_logs_result.scalar() or 0
    
    active_rules_result = await db.execute(
        select(func.count()).select_from(RiskRule).where(RiskRule.is_active == True)
    )
    active_rules = active_rules_result.scalar() or 0
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "total_logs": total_logs,
            "today_logs": today_logs,
            "pending_logs": pending_logs,
            "critical_pending": critical_logs,
            "high_pending": high_logs,
            "active_rules": active_rules
        }
    )

@router.get("/dashboard", response_model=ResponseModel[dict])
async def get_risk_dashboard(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    from datetime import datetime, timedelta
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    last_7_days = today - timedelta(days=7)
    
    risk_distribution = []
    levels = [RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL]
    
    for level in levels:
        count_result = await db.execute(
            select(func.count()).select_from(RiskLog).where(
                RiskLog.risk_level == level,
                RiskLog.created_at >= last_7_days
            )
        )
        count = count_result.scalar() or 0
        risk_distribution.append({
            "risk_level": level,
            "count": count
        })
    
    type_distribution = []
    risk_types = [
        "login_failed", "suspicious_ip", "abnormal_order",
        "payment_risk", "user_behaviour", "fraud_detection"
    ]
    
    for risk_type in risk_types:
        count_result = await db.execute(
            select(func.count()).select_from(RiskLog).where(
                RiskLog.risk_type == risk_type,
                RiskLog.created_at >= last_7_days
            )
        )
        count = count_result.scalar() or 0
        type_distribution.append({
            "risk_type": risk_type,
            "count": count
        })
    
    daily_trend = []
    for i in range(7):
        day = today - timedelta(days=i)
        next_day = day + timedelta(days=1)
        
        count_result = await db.execute(
            select(func.count()).select_from(RiskLog).where(
                RiskLog.created_at >= day,
                RiskLog.created_at < next_day
            )
        )
        count = count_result.scalar() or 0
        
        daily_trend.append({
            "date": day.strftime("%Y-%m-%d"),
            "count": count
        })
    
    daily_trend.reverse()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data={
            "risk_distribution": risk_distribution,
            "type_distribution": type_distribution,
            "daily_trend": daily_trend
        }
    )
