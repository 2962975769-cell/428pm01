from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class AdminStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"

class AdminUser(Base):
    __tablename__ = "admin_users"

    id = Column(Integer, primary_key=True, index=True)
    
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    
    nickname = Column(String(50), nullable=True)
    avatar = Column(String(500), nullable=True)
    
    role_id = Column(Integer, ForeignKey("admin_roles.id"), nullable=True)
    
    status = Column(String(20), default=AdminStatus.ACTIVE)
    
    last_login_at = Column(DateTime, nullable=True)
    last_login_ip = Column(String(50), nullable=True)
    
    is_super_admin = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    role = relationship("AdminRole", back_populates="admins")
    
    def __repr__(self):
        return f"<AdminUser {self.username}>"

class AdminRole(Base):
    __tablename__ = "admin_roles"

    id = Column(Integer, primary_key=True, index=True)
    
    name = Column(String(50), unique=True, nullable=False)
    name_en = Column(String(50), nullable=True)
    description = Column(String(500), nullable=True)
    
    permissions = Column(JSON, default=list)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    admins = relationship("AdminUser", back_populates="role", lazy="dynamic")
    
    def __repr__(self):
        return f"<AdminRole {self.name}>"

class AdminPermission(Base):
    __tablename__ = "admin_permissions"

    id = Column(Integer, primary_key=True, index=True)
    
    name = Column(String(100), nullable=False)
    name_en = Column(String(100), nullable=True)
    code = Column(String(100), unique=True, index=True, nullable=False)
    
    parent_id = Column(Integer, ForeignKey("admin_permissions.id"), nullable=True)
    
    module = Column(String(50), nullable=True)
    action = Column(String(50), nullable=True)
    
    description = Column(String(500), nullable=True)
    
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    parent = relationship("AdminPermission", remote_side=[id], backref="children")
    
    def __repr__(self):
        return f"<AdminPermission {self.code}>"
