from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Numeric, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class PointTransactionType(str, enum.Enum):
    EARN = "earn"
    SPEND = "spend"
    EXPIRE = "expire"
    REFUND = "refund"
    ADJUST = "adjust"

class PointTransactionStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Point(Base):
    __tablename__ = "points"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    
    total_earned = Column(Integer, default=0)
    total_spent = Column(Integer, default=0)
    total_expired = Column(Integer, default=0)
    current_balance = Column(Integer, default=0)
    
    lifetime_points = Column(Integer, default=0)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Point user_id={self.user_id}, balance={self.current_balance}>"

class PointTransaction(Base):
    __tablename__ = "point_transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_no = Column(String(50), unique=True, index=True, nullable=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    type = Column(String(20), nullable=False)
    status = Column(String(20), default=PointTransactionStatus.PENDING)
    
    points = Column(Integer, nullable=False)
    balance_before = Column(Integer, nullable=False)
    balance_after = Column(Integer, nullable=False)
    
    source = Column(String(50), nullable=True)
    source_id = Column(String(100), nullable=True)
    
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    
    description = Column(String(500), nullable=True)
    
    expire_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="point_transactions")
    
    def __repr__(self):
        return f"<PointTransaction {self.transaction_no}>"

class MembershipLevel(Base):
    __tablename__ = "membership_levels"

    id = Column(Integer, primary_key=True, index=True)
    
    name = Column(String(50), nullable=False)
    name_en = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    
    level = Column(Integer, unique=True, nullable=False)
    
    min_points = Column(Integer, default=0)
    max_points = Column(Integer, nullable=True)
    
    icon = Column(String(500), nullable=True)
    color = Column(String(20), nullable=True)
    
    discount_percent = Column(Integer, default=0)
    point_multiplier = Column(Numeric(3, 2), default=1.00)
    
    shipping_free_threshold = Column(Numeric(10, 2), nullable=True)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<MembershipLevel {self.name}>"

class MembershipBenefit(Base):
    __tablename__ = "membership_benefits"

    id = Column(Integer, primary_key=True, index=True)
    membership_level_id = Column(Integer, ForeignKey("membership_levels.id"), nullable=False)
    
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    benefit_type = Column(String(50), nullable=False)
    benefit_value = Column(JSON, default=dict)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<MembershipBenefit {self.name}>"
