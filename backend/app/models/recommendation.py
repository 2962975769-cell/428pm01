from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class BehaviorType(str, enum.Enum):
    VIEW = "view"
    CLICK = "click"
    ADD_TO_CART = "add_to_cart"
    REMOVE_FROM_CART = "remove_from_cart"
    PURCHASE = "purchase"
    FAVORITE = "favorite"
    SEARCH = "search"
    SHARE = "share"
    COMMENT = "comment"
    REVIEW = "review"

class UserBehavior(Base):
    __tablename__ = "user_behaviors"

    id = Column(Integer, primary_key=True, index=True)
    behavior_no = Column(String(50), unique=True, index=True, nullable=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    category_id = Column(Integer, ForeignKey("product_categories.id"), nullable=True)
    brand_id = Column(Integer, ForeignKey("product_brands.id"), nullable=True)
    
    behavior_type = Column(String(30), nullable=False)
    
    target_type = Column(String(50), nullable=True)
    target_id = Column(Integer, nullable=True)
    
    session_id = Column(String(100), nullable=True)
    
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    device_info = Column(JSON, default=dict)
    
    referrer = Column(String(500), nullable=True)
    
    search_keyword = Column(String(200), nullable=True)
    search_filters = Column(JSON, default=dict)
    
    duration_seconds = Column(Integer, nullable=True)
    scroll_depth = Column(Integer, nullable=True)
    
    extra_data = Column(JSON, default=dict)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="behaviors")
    
    def __repr__(self):
        return f"<UserBehavior {self.behavior_type}>"

class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    recommendation_no = Column(String(50), unique=True, index=True, nullable=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    
    recommendation_type = Column(String(50), nullable=False)
    
    recommended_products = Column(JSON, default=list)
    
    algorithm = Column(String(50), nullable=True)
    model_version = Column(String(50), nullable=True)
    
    score = Column(Numeric(5, 4), nullable=True)
    
    context = Column(JSON, default=dict)
    
    is_used = Column(Boolean, default=False)
    used_at = Column(DateTime, nullable=True)
    
    expires_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    product = relationship("Product", back_populates="recommendations")
    
    def __repr__(self):
        return f"<Recommendation {self.recommendation_type}>"
