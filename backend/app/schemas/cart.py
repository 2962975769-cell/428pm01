from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal

class CartItemBase(BaseModel):
    product_id: int
    sku_id: Optional[int] = None
    quantity: int = Field(1, ge=1)
    selected_attributes: dict = {}

    class Config:
        from_attributes = True

class CartItemCreate(CartItemBase):
    pass

class CartItemUpdate(BaseModel):
    quantity: Optional[int] = Field(None, ge=1)
    is_selected: Optional[int] = None

    class Config:
        from_attributes = True

class CartItemResponse(CartItemBase):
    id: int
    cart_id: int
    unit_price: Decimal
    total_price: Decimal
    is_selected: int
    product_name: Optional[str] = None
    product_image: Optional[str] = None
    product_slug: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class CartResponse(BaseModel):
    id: int
    user_id: int
    total_quantity: int
    total_amount: Decimal
    items: List[CartItemResponse]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class AddToCartRequest(BaseModel):
    product_id: int
    sku_id: Optional[int] = None
    quantity: int = Field(1, ge=1)
    selected_attributes: dict = {}

    class Config:
        from_attributes = True

class UpdateCartRequest(BaseModel):
    quantity: Optional[int] = Field(None, ge=1)
    is_selected: Optional[int] = None

    class Config:
        from_attributes = True
