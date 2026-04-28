from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Numeric, JSON, Date
from sqlalchemy.orm import relationship
from datetime import datetime, date
import enum

from app.database import Base

class PromotionType(str, enum.Enum):
    DISCOUNT = "discount"
    FULL_REDUCTION = "full_reduction"
    BUY_ONE_GET_ONE = "buy_one_get_one"
    FLASH_SALE = "flash_sale"
    NEW_USER = "new_user"
    MEMBER_EXCLUSIVE = "member_exclusive"

class PromotionStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    SCHEDULED = "scheduled"
    ENDED = "ended"
    CANCELLED = "cancelled"

class CouponType(str, enum.Enum):
    FIXED_AMOUNT = "fixed_amount"
    PERCENTAGE = "percentage"
    FREE_SHIPPING = "free_shipping"

class CouponStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    EXPIRED = "expired"
    DEPLETED = "depleted"

class Promotion(Base):
    __tablename__ = "promotions"

    id = Column(Integer, primary_key=True, index=True)
    promotion_no = Column(String(50), unique=True, index=True, nullable=False)
    
    name = Column(String(200), nullable=False)
    name_en = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    
    type = Column(String(30), nullable=False)
    
    config = Column(JSON, default=dict)
    
    applicable_products = Column(JSON, default=list)
    excluded_products = Column(JSON, default=list)
    applicable_categories = Column(JSON, default=list)
    applicable_brands = Column(JSON, default=list)
    
    applicable_user_levels = Column(JSON, default=list)
    
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    
    usage_limit = Column(Integer, nullable=True)
    usage_count = Column(Integer, default=0)
    
    per_user_limit = Column(Integer, default=1)
    
    min_order_amount = Column(Numeric(10, 2), nullable=True)
    
    status = Column(String(20), default=PromotionStatus.DRAFT)
    
    is_featured = Column(Boolean, default=False)
    
    banner_image = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Promotion {self.name}>"

class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True, index=True)
    coupon_code = Column(String(50), unique=True, index=True, nullable=False)
    
    name = Column(String(200), nullable=False)
    name_en = Column(String(200), nullable=True)
    description = Column(Text, nullable=True)
    
    type = Column(String(30), nullable=False)
    
    discount_amount = Column(Numeric(10, 2), nullable=True)
    discount_percent = Column(Integer, nullable=True)
    max_discount_amount = Column(Numeric(10, 2), nullable=True)
    
    min_order_amount = Column(Numeric(10, 2), nullable=True)
    
    applicable_products = Column(JSON, default=list)
    excluded_products = Column(JSON, default=list)
    applicable_categories = Column(JSON, default=list)
    
    applicable_user_levels = Column(JSON, default=list)
    
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    
    total_quantity = Column(Integer, default=0)
    used_quantity = Column(Integer, default=0)
    
    per_user_limit = Column(Integer, default=1)
    
    is_public = Column(Boolean, default=True)
    is_new_user_only = Column(Boolean, default=False)
    
    status = Column(String(20), default=CouponStatus.ACTIVE)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Coupon {self.coupon_code}>"

class CouponUsage(Base):
    __tablename__ = "coupon_usages"

    id = Column(Integer, primary_key=True, index=True)
    coupon_id = Column(Integer, ForeignKey("coupons.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    
    usage_no = Column(String(50), unique=True, index=True, nullable=False)
    
    discount_amount = Column(Numeric(10, 2), nullable=False)
    
    order_amount = Column(Numeric(10, 2), nullable=True)
    
    used_at = Column(DateTime, default=datetime.utcnow)
    
    is_cancelled = Column(Boolean, default=False)
    cancelled_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<CouponUsage {self.usage_no}>"

class DiscountCode(Base):
    __tablename__ = "discount_codes"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)
    
    name = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    discount_type = Column(String(30), nullable=False)
    discount_value = Column(Numeric(10, 2), nullable=False)
    
    min_order_amount = Column(Numeric(10, 2), nullable=True)
    
    total_uses = Column(Integer, default=0)
    max_uses = Column(Integer, nullable=True)
    
    per_user_limit = Column(Integer, default=1)
    
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<DiscountCode {self.code}>"
