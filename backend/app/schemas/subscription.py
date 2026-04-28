from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime, date
from decimal import Decimal
from enum import Enum

class SubscriptionStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    CANCELLED = "cancelled"
    EXPIRED = "expired"

class SubscriptionPlanBase(BaseModel):
    name: str = Field(..., max_length=100)
    name_en: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    cycle_type: str = Field(..., max_length=20)
    cycle_value: int = 1
    price: Decimal = Field(..., gt=0)
    original_price: Optional[Decimal] = None
    discount_percent: int = 0
    shipping_included: bool = True
    suitable_pet_types: List[str] = []
    products: List[dict] = []
    is_active: bool = True
    sort_order: int = 0

    class Config:
        from_attributes = True

class SubscriptionPlanResponse(SubscriptionPlanBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class SubscriptionBase(BaseModel):
    plan_id: int
    pet_id: Optional[int] = None
    total_cycles: int = 12
    cycle_days: int = 30
    custom_products: List[dict] = []
    address_id: Optional[int] = None

    class Config:
        from_attributes = True

class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionResponse(SubscriptionBase):
    id: int
    subscription_no: str
    user_id: int
    status: str
    start_date: date
    next_delivery_date: Optional[date]
    end_date: Optional[date]
    completed_cycles: int
    remaining_cycles: int
    total_amount: Decimal
    paid_amount: Decimal
    paused_at: Optional[datetime]
    cancelled_at: Optional[datetime]
    cancel_reason: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
