from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal
from enum import Enum

class OrderStatus(str, Enum):
    PENDING_PAYMENT = "pending_payment"
    PAID = "paid"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    AFTER_SALES = "after_sales"

class OrderBase(BaseModel):
    order_no: str
    status: str = OrderStatus.PENDING_PAYMENT
    subtotal_amount: Decimal
    shipping_fee: Decimal
    discount_amount: Decimal
    coupon_discount: Decimal
    points_discount: Decimal
    total_amount: Decimal
    paid_amount: Decimal
    payment_method: Optional[str] = None
    shipping_method: Optional[str] = None
    tracking_no: Optional[str] = None
    customer_notes: Optional[str] = None
    points_used: int = 0

    class Config:
        from_attributes = True

class OrderCreate(OrderBase):
    pass

class OrderUpdate(BaseModel):
    status: Optional[str] = None
    shipping_method: Optional[str] = None
    tracking_no: Optional[str] = None
    customer_notes: Optional[str] = None
    admin_notes: Optional[str] = None

    class Config:
        from_attributes = True

class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    product_id: int
    sku_id: Optional[int] = None
    product_name: str
    sku_code: Optional[str] = None
    quantity: int
    unit_price: Decimal
    total_price: Decimal
    attributes: dict
    image: Optional[str] = None
    is_reviewed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class OrderPaymentResponse(BaseModel):
    id: int
    order_id: int
    payment_no: str
    payment_method: str
    payment_gateway: str
    amount: Decimal
    currency: str
    status: str
    gateway_transaction_id: Optional[str] = None
    paid_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class OrderLogisticsResponse(BaseModel):
    id: int
    order_id: int
    shipping_company: str
    shipping_company_code: Optional[str] = None
    tracking_no: str
    sender_address: dict
    receiver_address: dict
    tracking_info: list
    estimated_delivery_date: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class OrderResponse(OrderBase):
    id: int
    user_id: int
    shipping_address: dict
    coupon_id: Optional[int] = None
    paid_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancel_reason: Optional[str] = None
    admin_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    items: List[OrderItemResponse] = []
    payments: List[OrderPaymentResponse] = []
    logistics: Optional[OrderLogisticsResponse] = None

    class Config:
        from_attributes = True

class OrderListResponse(BaseModel):
    id: int
    order_no: str
    user_id: int
    status: str
    subtotal_amount: Decimal
    shipping_fee: Decimal
    discount_amount: Decimal
    total_amount: Decimal
    paid_amount: Decimal
    payment_method: Optional[str] = None
    shipping_method: Optional[str] = None
    tracking_no: Optional[str] = None
    paid_at: Optional[datetime] = None
    shipped_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    item_count: int = 0
    first_product_name: Optional[str] = None
    first_product_image: Optional[str] = None
    username: Optional[str] = None
    user_nickname: Optional[str] = None

    class Config:
        from_attributes = True

class CreateOrderRequest(BaseModel):
    address_id: int
    coupon_code: Optional[str] = None
    use_points: Optional[int] = None
    shipping_method: Optional[str] = None
    customer_notes: Optional[str] = None

    class Config:
        from_attributes = True

class AfterSalesRequest(BaseModel):
    type: str
    reason: str
    description: Optional[str] = None
    order_item_id: Optional[int] = None
    quantity: int = 1
    refund_amount: Optional[Decimal] = None
    images: List[str] = []

    class Config:
        from_attributes = True

class AfterSalesResponse(BaseModel):
    id: int
    order_id: int
    order_item_id: Optional[int] = None
    after_sales_no: str
    type: str
    reason: str
    description: Optional[str] = None
    quantity: int
    refund_amount: Decimal
    images: List[str]
    status: str
    seller_response: Optional[str] = None
    seller_notes: Optional[str] = None
    refund_completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
