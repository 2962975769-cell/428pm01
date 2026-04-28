from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Numeric, JSON, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
import enum

from app.database import Base

class SubscriptionStatus(str, enum.Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    EXPIRED = "expired"

class SubscriptionPlan(Base):
    __tablename__ = "subscription_plans"

    id = Column(Integer, primary_key=True, index=True)
    
    name = Column(String(100), nullable=False)
    name_en = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    
    cycle_type = Column(String(20), nullable=False)
    cycle_value = Column(Integer, default=1)
    
    price = Column(Numeric(10, 2), nullable=False)
    original_price = Column(Numeric(10, 2), nullable=True)
    
    discount_percent = Column(Integer, default=0)
    
    shipping_included = Column(Boolean, default=True)
    
    suitable_pet_types = Column(JSON, default=list)
    
    products = Column(JSON, default=list)
    
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<SubscriptionPlan {self.name}>"

class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    subscription_no = Column(String(50), unique=True, index=True, nullable=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("subscription_plans.id"), nullable=False)
    
    pet_id = Column(Integer, ForeignKey("pets.id"), nullable=True)
    
    status = Column(String(20), default=SubscriptionStatus.ACTIVE)
    
    start_date = Column(Date, nullable=False)
    next_delivery_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    
    total_cycles = Column(Integer, default=0)
    completed_cycles = Column(Integer, default=0)
    remaining_cycles = Column(Integer, default=0)
    
    total_amount = Column(Numeric(10, 2), nullable=False)
    paid_amount = Column(Numeric(10, 2), default=0)
    
    shipping_address_id = Column(Integer, ForeignKey("addresses.id"), nullable=True)
    
    custom_products = Column(JSON, default=list)
    
    paused_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    cancel_reason = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="subscriptions")
    
    def __repr__(self):
        return f"<Subscription {self.subscription_no}>"
