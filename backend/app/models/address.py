from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base

class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=False)
    alternative_phone = Column(String(20), nullable=True)
    
    province = Column(String(50), nullable=False)
    province_code = Column(String(20), nullable=True)
    city = Column(String(50), nullable=False)
    city_code = Column(String(20), nullable=True)
    district = Column(String(50), nullable=False)
    district_code = Column(String(20), nullable=True)
    street = Column(String(200), nullable=False)
    detail = Column(String(200), nullable=True)
    postal_code = Column(String(10), nullable=True)
    
    full_address = Column(String(500), nullable=False)
    
    is_default = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    
    label = Column(String(20), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="addresses")
    
    def __repr__(self):
        return f"<Address {self.name} - {self.full_address}>"
