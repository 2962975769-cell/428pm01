from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskStatus(str, enum.Enum):
    PENDING = "pending"
    REVIEWED = "reviewed"
    BLOCKED = "blocked"
    CLEARED = "cleared"

class RiskRule(Base):
    __tablename__ = "risk_rules"

    id = Column(Integer, primary_key=True, index=True)
    
    name = Column(String(100), nullable=False)
    name_en = Column(String(100), nullable=True)
    code = Column(String(100), unique=True, index=True, nullable=False)
    
    description = Column(String(500), nullable=True)
    
    rule_type = Column(String(50), nullable=False)
    
    conditions = Column(JSON, default=dict)
    actions = Column(JSON, default=list)
    
    risk_level = Column(String(20), default=RiskLevel.MEDIUM)
    
    threshold_value = Column(Numeric(10, 2), nullable=True)
    threshold_unit = Column(String(20), nullable=True)
    
    time_window_minutes = Column(Integer, nullable=True)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<RiskRule {self.name}>"

class RiskLog(Base):
    __tablename__ = "risk_logs"

    id = Column(Integer, primary_key=True, index=True)
    log_no = Column(String(50), unique=True, index=True, nullable=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    admin_id = Column(Integer, ForeignKey("admin_users.id"), nullable=True)
    
    rule_id = Column(Integer, ForeignKey("risk_rules.id"), nullable=True)
    
    risk_type = Column(String(50), nullable=False)
    risk_level = Column(String(20), default=RiskLevel.MEDIUM)
    
    target_type = Column(String(50), nullable=True)
    target_id = Column(String(100), nullable=True)
    
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    device_info = Column(JSON, default=dict)
    
    request_data = Column(JSON, default=dict)
    response_data = Column(JSON, default=dict)
    
    description = Column(String(500), nullable=True)
    
    status = Column(String(20), default=RiskStatus.PENDING)
    
    reviewer_id = Column(Integer, ForeignKey("admin_users.id"), nullable=True)
    review_notes = Column(String(500), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<RiskLog {self.log_no}>"
