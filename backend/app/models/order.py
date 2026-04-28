from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Numeric, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class OrderStatus(str, enum.Enum):
    PENDING_PAYMENT = "pending_payment"
    PAID = "paid"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    AFTER_SALES = "after_sales"

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_no = Column(String(50), unique=True, index=True, nullable=False)
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    status = Column(String(30), default=OrderStatus.PENDING_PAYMENT)
    
    subtotal_amount = Column(Numeric(10, 2), nullable=False)
    shipping_fee = Column(Numeric(10, 2), default=0)
    discount_amount = Column(Numeric(10, 2), default=0)
    coupon_discount = Column(Numeric(10, 2), default=0)
    points_discount = Column(Numeric(10, 2), default=0)
    total_amount = Column(Numeric(10, 2), nullable=False)
    paid_amount = Column(Numeric(10, 2), default=0)
    
    payment_method = Column(String(50), nullable=True)
    payment_status = Column(String(20), default="pending")
    
    shipping_address_id = Column(Integer, ForeignKey("addresses.id"), nullable=True)
    shipping_address = Column(JSON, default=dict)
    shipping_method = Column(String(50), nullable=True)
    tracking_no = Column(String(50), nullable=True)
    
    coupon_id = Column(Integer, ForeignKey("coupons.id"), nullable=True)
    points_used = Column(Integer, default=0)
    
    customer_notes = Column(Text, nullable=True)
    admin_notes = Column(Text, nullable=True)
    
    paid_at = Column(DateTime, nullable=True)
    shipped_at = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    cancelled_at = Column(DateTime, nullable=True)
    
    cancel_reason = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", lazy="dynamic")
    payments = relationship("OrderPayment", back_populates="order", lazy="dynamic")
    logistics = relationship("OrderLogistics", back_populates="order", uselist=False)
    after_sales = relationship("OrderAfterSales", back_populates="order", lazy="dynamic")
    
    def __repr__(self):
        return f"<Order {self.order_no}>"

class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    sku_id = Column(Integer, ForeignKey("product_skus.id"), nullable=True)
    
    product_name = Column(String(200), nullable=False)
    sku_code = Column(String(50), nullable=True)
    
    quantity = Column(Integer, default=1)
    unit_price = Column(Numeric(10, 2), nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)
    
    attributes = Column(JSON, default=dict)
    
    image = Column(String(500), nullable=True)
    
    is_reviewed = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")
    
    def __repr__(self):
        return f"<OrderItem {self.id}>"

class OrderPayment(Base):
    __tablename__ = "order_payments"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    payment_id = Column(Integer, ForeignKey("payments.id"), nullable=True)
    
    payment_no = Column(String(50), unique=True, index=True, nullable=False)
    payment_method = Column(String(50), nullable=False)
    payment_gateway = Column(String(50), nullable=False)
    
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(10), default="CNY")
    
    status = Column(String(20), default="pending")
    
    gateway_transaction_id = Column(String(100), nullable=True)
    gateway_response = Column(JSON, default=dict)
    
    paid_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    order = relationship("Order", back_populates="payments")
    
    def __repr__(self):
        return f"<OrderPayment {self.payment_no}>"

class OrderLogistics(Base):
    __tablename__ = "order_logistics"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, unique=True)
    
    shipping_company = Column(String(100), nullable=False)
    shipping_company_code = Column(String(50), nullable=True)
    tracking_no = Column(String(50), unique=True, index=True, nullable=False)
    
    sender_address = Column(JSON, default=dict)
    receiver_address = Column(JSON, default=dict)
    
    tracking_info = Column(JSON, default=list)
    
    estimated_delivery_date = Column(DateTime, nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    order = relationship("Order", back_populates="logistics")
    
    def __repr__(self):
        return f"<OrderLogistics {self.tracking_no}>"

class OrderAfterSales(Base):
    __tablename__ = "order_after_sales"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    order_item_id = Column(Integer, ForeignKey("order_items.id"), nullable=True)
    
    after_sales_no = Column(String(50), unique=True, index=True, nullable=False)
    
    type = Column(String(20), nullable=False)
    reason = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    quantity = Column(Integer, default=1)
    refund_amount = Column(Numeric(10, 2), nullable=False)
    
    images = Column(JSON, default=list)
    
    status = Column(String(20), default="pending")
    
    seller_response = Column(Text, nullable=True)
    seller_notes = Column(Text, nullable=True)
    
    refund_completed_at = Column(DateTime, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    order = relationship("Order", back_populates="after_sales")
    
    def __repr__(self):
        return f"<OrderAfterSales {self.after_sales_no}>"
