from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal
from enum import Enum

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class PaymentMethod(str, Enum):
    ALIPAY = "alipay"
    WECHAT_PAY = "wechat_pay"
    UNIONPAY = "unionpay"
    CREDIT_CARD = "credit_card"
    PAYPAL = "paypal"
    POINTS = "points"
    BALANCE = "balance"

class PaymentBase(BaseModel):
    payment_no: str
    payment_method: str
    payment_gateway: str
    amount: Decimal
    currency: str = "CNY"
    status: str = PaymentStatus.PENDING

    class Config:
        from_attributes = True

class PaymentCreate(PaymentBase):
    user_id: int
    order_id: Optional[int] = None

class PaymentResponse(PaymentBase):
    id: int
    user_id: int
    order_id: Optional[int] = None
    gateway_order_id: Optional[str] = None
    gateway_transaction_id: Optional[str] = None
    request_data: dict
    response_data: dict
    callback_data: dict
    paid_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    fail_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PaymentRequest(BaseModel):
    order_id: int
    payment_method: str
    payment_gateway: Optional[str] = None
    return_url: Optional[str] = None
    notify_url: Optional[str] = None

    class Config:
        from_attributes = True

class PaymentCallbackRequest(BaseModel):
    payment_no: Optional[str] = None
    out_trade_no: Optional[str] = None
    trade_no: Optional[str] = None
    trade_status: Optional[str] = None
    status: Optional[str] = None
    amount: Optional[Decimal] = None
    sign: Optional[str] = None

    class Config:
        from_attributes = True
