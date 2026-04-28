from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class AddressBase(BaseModel):
    name: str = Field(..., max_length=50)
    phone: str = Field(..., max_length=20)
    alternative_phone: Optional[str] = Field(None, max_length=20)
    
    province: str = Field(..., max_length=50)
    province_code: Optional[str] = Field(None, max_length=20)
    city: str = Field(..., max_length=50)
    city_code: Optional[str] = Field(None, max_length=20)
    district: str = Field(..., max_length=50)
    district_code: Optional[str] = Field(None, max_length=20)
    street: str = Field(..., max_length=200)
    detail: Optional[str] = Field(None, max_length=200)
    postal_code: Optional[str] = Field(None, max_length=10)
    
    is_default: bool = False
    label: Optional[str] = Field(None, max_length=20)

    class Config:
        from_attributes = True

class AddressCreate(AddressBase):
    pass

class AddressUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=20)
    alternative_phone: Optional[str] = Field(None, max_length=20)
    
    province: Optional[str] = Field(None, max_length=50)
    province_code: Optional[str] = Field(None, max_length=20)
    city: Optional[str] = Field(None, max_length=50)
    city_code: Optional[str] = Field(None, max_length=20)
    district: Optional[str] = Field(None, max_length=50)
    district_code: Optional[str] = Field(None, max_length=20)
    street: Optional[str] = Field(None, max_length=200)
    detail: Optional[str] = Field(None, max_length=200)
    postal_code: Optional[str] = Field(None, max_length=10)
    
    is_default: Optional[bool] = None
    label: Optional[str] = Field(None, max_length=20)

    class Config:
        from_attributes = True

class AddressResponse(AddressBase):
    id: int
    user_id: int
    full_address: str
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
