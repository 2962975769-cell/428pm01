from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from decimal import Decimal
import logging
import json

from app.database import get_async_db
from app.models import Order, OrderStatus, Payment, PaymentStatus, OrderPayment, Point, PointTransaction
from app.schemas.payment import (
    PaymentResponse,
    PaymentRequest,
    PaymentCallbackRequest
)
from app.schemas.common import ResponseModel, SuccessResponse
from app.core.dependencies import get_current_active_user
from app.core.security import generate_payment_no, generate_order_no
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

async def process_payment_success(
    db: AsyncSession,
    payment: Payment,
    order: Order,
    gateway_transaction_id: Optional[str] = None
):
    payment.status = PaymentStatus.SUCCESS
    payment.paid_at = datetime.utcnow()
    payment.gateway_transaction_id = gateway_transaction_id
    
    order.status = OrderStatus.PAID
    order.paid_at = datetime.utcnow()
    order.paid_amount = order.total_amount
    
    order_payment = OrderPayment(
        order_id=order.id,
        payment_id=payment.id,
        payment_no=payment.payment_no,
        payment_method=payment.payment_method,
        payment_gateway=payment.payment_gateway,
        amount=payment.amount,
        currency=payment.currency,
        status="success",
        gateway_transaction_id=gateway_transaction_id,
        paid_at=datetime.utcnow()
    )
    db.add(order_payment)
    
    await db.commit()
    
    logger.info(f"支付成功: 订单 {order.order_no}, 支付金额 {payment.amount}")

async def process_payment_failed(
    db: AsyncSession,
    payment: Payment,
    fail_reason: str
):
    payment.status = PaymentStatus.FAILED
    payment.failed_at = datetime.utcnow()
    payment.fail_reason = fail_reason
    
    await db.commit()
    
    logger.warning(f"支付失败: 支付号 {payment.payment_no}, 原因: {fail_reason}")

@router.post("/create", response_model=ResponseModel[dict])
async def create_payment(
    request: PaymentRequest,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    order_result = await db.execute(
        select(Order).where(
            Order.id == request.order_id,
            Order.user_id == current_user.id
        )
    )
    order = order_result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.status != OrderStatus.PENDING_PAYMENT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="订单状态不允许支付"
        )
    
    if order.total_amount <= 0:
        payment_no = generate_payment_no()
        payment = Payment(
            payment_no=payment_no,
            user_id=current_user.id,
            order_id=order.id,
            payment_method=request.payment_method,
            payment_gateway="internal",
            amount=order.total_amount,
            currency="CNY",
            status=PaymentStatus.SUCCESS
        )
        db.add(payment)
        
        await process_payment_success(db, payment, order)
        
        return ResponseModel(
            success=True,
            code=200,
            message="支付成功",
            data={
                "payment_no": payment_no,
                "status": "success",
                "redirect_url": f"/orders/{order.id}"
            }
        )
    
    payment_no = generate_payment_no()
    
    payment = Payment(
        payment_no=payment_no,
        user_id=current_user.id,
        order_id=order.id,
        payment_method=request.payment_method,
        payment_gateway=request.payment_gateway or "default",
        amount=order.total_amount,
        currency="CNY",
        status=PaymentStatus.PENDING,
        request_data={
            "payment_method": request.payment_method,
            "order_no": order.order_no,
            "return_url": request.return_url,
            "notify_url": request.notify_url
        }
    )
    db.add(payment)
    await db.commit()
    await db.refresh(payment)
    
    payment_url = None
    if request.payment_method == "alipay":
        payment_url = f"{settings.PAYMENT_GATEWAY_URL}/alipay/pay?order_no={payment_no}&amount={order.total_amount}"
    elif request.payment_method == "wechat_pay":
        payment_url = f"{settings.PAYMENT_GATEWAY_URL}/wechat/pay?order_no={payment_no}&amount={order.total_amount}"
    elif request.payment_method == "unionpay":
        payment_url = f"{settings.PAYMENT_GATEWAY_URL}/unionpay/pay?order_no={payment_no}&amount={order.total_amount}"
    else:
        payment_url = f"/payments/{payment_no}/process"
    
    return ResponseModel(
        success=True,
        code=200,
        message="支付订单创建成功",
        data={
            "payment_no": payment_no,
            "amount": float(order.total_amount),
            "payment_method": request.payment_method,
            "payment_url": payment_url,
            "status": "pending"
        }
    )

@router.get("/{payment_no}", response_model=ResponseModel[PaymentResponse])
async def get_payment(
    payment_no: str,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Payment).where(
            Payment.payment_no == payment_no,
            Payment.user_id == current_user.id
        )
    )
    payment = result.scalar_one_or_none()
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支付记录不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=PaymentResponse.model_validate(payment)
    )

@router.post("/{payment_no}/cancel", response_model=ResponseModel[SuccessResponse])
async def cancel_payment(
    payment_no: str,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Payment).where(
            Payment.payment_no == payment_no,
            Payment.user_id == current_user.id
        )
    )
    payment = result.scalar_one_or_none()
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支付记录不存在"
        )
    
    if payment.status != PaymentStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="当前支付状态无法取消"
        )
    
    payment.status = PaymentStatus.CANCELLED
    payment.cancelled_at = datetime.utcnow()
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="支付已取消",
        data=SuccessResponse()
    )

@router.post("/callback/{payment_gateway}")
async def payment_callback(
    payment_gateway: str,
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db)
):
    try:
        body = await request.json()
    except:
        body = {}
    
    payment_no = body.get("payment_no") or body.get("out_trade_no") or body.get("order_no")
    
    if not payment_no:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="支付号不能为空"
        )
    
    result = await db.execute(
        select(Payment).options(
            selectinload(Payment.order)
        ).where(Payment.payment_no == payment_no)
    )
    payment = result.scalar_one_or_none()
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支付记录不存在"
        )
    
    if payment.status != PaymentStatus.PENDING:
        return ResponseModel(
            success=True,
            code=200,
            message="支付状态已处理"
        )
    
    transaction_status = body.get("status") or body.get("trade_status")
    transaction_id = body.get("transaction_id") or body.get("trade_no")
    
    if transaction_status in ["success", "TRADE_SUCCESS", "SUCCESS"]:
        background_tasks.add_task(
            process_payment_success,
            db, payment, payment.order, transaction_id
        )
        
        return ResponseModel(
            success=True,
            code=200,
            message="支付成功"
        )
    else:
        fail_reason = body.get("fail_reason") or body.get("reason") or "支付失败"
        background_tasks.add_task(
            process_payment_failed,
            db, payment, fail_reason
        )
        
        return ResponseModel(
            success=False,
            code=400,
            message=fail_reason
        )

@router.post("/{payment_no}/simulate-success")
async def simulate_payment_success(
    payment_no: str,
    db: AsyncSession = Depends(get_async_db)
):
    if not settings.DEBUG:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="仅在调试模式下可用"
        )
    
    result = await db.execute(
        select(Payment).options(
            selectinload(Payment.order)
        ).where(Payment.payment_no == payment_no)
    )
    payment = result.scalar_one_or_none()
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="支付记录不存在"
        )
    
    if payment.status != PaymentStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="支付状态无法处理"
        )
    
    await process_payment_success(db, payment, payment.order, f"SIM_{payment_no}")
    
    return ResponseModel(
        success=True,
        code=200,
        message="模拟支付成功",
        data={
            "payment_no": payment_no,
            "status": "success"
        }
    )

@router.post("/order/{order_id}/pay-points", response_model=ResponseModel[SuccessResponse])
async def pay_with_points(
    order_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    order_result = await db.execute(
        select(Order).where(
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
    
    if order.status != OrderStatus.PENDING_PAYMENT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="订单状态不允许支付"
        )
    
    point_rate = Decimal(100)
    required_points = int(order.total_amount * point_rate)
    
    if current_user.points_balance < required_points:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"积分不足，需要 {required_points} 积分"
        )
    
    payment_no = generate_payment_no()
    payment = Payment(
        payment_no=payment_no,
        user_id=current_user.id,
        order_id=order.id,
        payment_method="points",
        payment_gateway="internal",
        amount=order.total_amount,
        currency="CNY",
        status=PaymentStatus.SUCCESS
    )
    db.add(payment)
    
    point_transaction = PointTransaction(
        transaction_no=generate_order_no("PT"),
        user_id=current_user.id,
        type="spend",
        status="completed",
        points=required_points,
        balance_before=current_user.points_balance,
        balance_after=current_user.points_balance - required_points,
        source="order_payment",
        source_id=str(order.id),
        description=f"订单 {order.order_no} 使用积分支付"
    )
    db.add(point_transaction)
    
    current_user.points_balance -= required_points
    
    await process_payment_success(db, payment, order)
    
    return ResponseModel(
        success=True,
        code=200,
        message="积分支付成功",
        data=SuccessResponse()
    )
