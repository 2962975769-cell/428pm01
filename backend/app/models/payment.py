from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Numeric, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class PaymentMethod(str, enum.Enum):
    ALIPAY = "alipay"
    WECHAT_PAY = "wechat_pay"
    UNIONPAY = "unionpay"
    CREDIT_CARD = "credit_card"
    PAYPAL = "paypal"
    POINTS = "points"
    BALANCE = "balance"

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    payment_no = Column(String(50), unique=True, index=True, nullable=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    
    payment_method = Column(String(30), nullable=False)
    payment_gateway = Column(String(50), nullable=False)
    
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(10), default="CNY")
    
    status = Column(String(20), default=PaymentStatus.PENDING)
    
    gateway_order_id = Column(String(100), nullable=True)
    gateway_transaction_id = Column(String(100), nullable=True)
    
    request_data = Column(JSON, default=dict)
    response_data = Column(JSON, default=dict)
    callback_data = Column(JSON, default=dict)
    
    paid_at = Column(DateTime, nullable=True)
    failed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    
    fail_reason = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Payment {self.payment_no}>"
