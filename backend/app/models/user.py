from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum, Text, Date
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

class UserStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    phone = Column(String(20), unique=True, index=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    
    nickname = Column(String(50), nullable=True)
    avatar = Column(String(500), nullable=True)
    gender = Column(String(10), nullable=True)
    birthday = Column(Date, nullable=True)
    
    role = Column(SQLEnum(UserRole), default=UserRole.USER)
    status = Column(SQLEnum(UserStatus), default=UserStatus.PENDING_VERIFICATION)
    
    mfa_enabled = Column(Boolean, default=False)
    mfa_secret = Column(String(255), nullable=True)
    mfa_method = Column(String(20), default="email")
    
    email_verified = Column(Boolean, default=False)
    phone_verified = Column(Boolean, default=False)
    
    last_login_at = Column(DateTime, nullable=True)
    last_login_ip = Column(String(50), nullable=True)
    
    points_balance = Column(Integer, default=0)
    membership_level_id = Column(Integer, nullable=True)
    
    preferred_language = Column(String(10), default="zh-CN")
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    pets = relationship("Pet", back_populates="user", lazy="dynamic")
    addresses = relationship("Address", back_populates="user", lazy="dynamic")
    carts = relationship("Cart", back_populates="user", lazy="dynamic")
    orders = relationship("Order", back_populates="user", lazy="dynamic")
    subscriptions = relationship("Subscription", back_populates="user", lazy="dynamic")
    posts = relationship("Post", back_populates="user", lazy="dynamic")
    comments = relationship("Comment", back_populates="user", lazy="dynamic")
    point_transactions = relationship("PointTransaction", back_populates="user", lazy="dynamic")
    behaviors = relationship("UserBehavior", back_populates="user", lazy="dynamic")
    
    def __repr__(self):
        return f"<User {self.username}>"
