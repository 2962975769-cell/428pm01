from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Date, ForeignKey, Numeric, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class ProductStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"

class ProductCategory(Base):
    __tablename__ = "product_categories"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("product_categories.id"), nullable=True)
    
    name = Column(String(100), nullable=False)
    name_en = Column(String(100), nullable=True)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    
    description = Column(Text, nullable=True)
    icon = Column(String(500), nullable=True)
    image = Column(String(500), nullable=True)
    
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    
    pet_types = Column(JSON, default=list)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    parent = relationship("ProductCategory", remote_side=[id], backref="children")
    products = relationship("Product", back_populates="category", lazy="dynamic")
    
    def __repr__(self):
        return f"<ProductCategory {self.name}>"

class ProductBrand(Base):
    __tablename__ = "product_brands"

    id = Column(Integer, primary_key=True, index=True)
    
    name = Column(String(100), nullable=False)
    name_en = Column(String(100), nullable=True)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    
    description = Column(Text, nullable=True)
    logo = Column(String(500), nullable=True)
    website = Column(String(500), nullable=True)
    
    country = Column(String(50), nullable=True)
    
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    products = relationship("Product", back_populates="brand", lazy="dynamic")
    
    def __repr__(self):
        return f"<ProductBrand {self.name}>"

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("product_categories.id"), nullable=False)
    brand_id = Column(Integer, ForeignKey("product_brands.id"), nullable=True)
    
    name = Column(String(200), nullable=False)
    name_en = Column(String(200), nullable=True)
    slug = Column(String(200), unique=True, index=True, nullable=False)
    
    sku = Column(String(50), unique=True, index=True, nullable=False)
    
    description = Column(Text, nullable=True)
    short_description = Column(String(500), nullable=True)
    
    base_price = Column(Numeric(10, 2), nullable=False)
    sale_price = Column(Numeric(10, 2), nullable=True)
    cost_price = Column(Numeric(10, 2), nullable=True)
    
    stock_quantity = Column(Integer, default=0)
    low_stock_threshold = Column(Integer, default=10)
    
    weight = Column(Numeric(10, 2), nullable=True)
    dimensions = Column(JSON, default=dict)
    
    main_image = Column(String(500), nullable=True)
    images = Column(JSON, default=list)
    
    attributes = Column(JSON, default=dict)
    specifications = Column(JSON, default=list)
    
    suitable_pet_types = Column(JSON, default=list)
    suitable_pet_breeds = Column(JSON, default=list)
    suitable_pet_ages = Column(JSON, default=list)
    
    is_featured = Column(Boolean, default=False)
    is_new = Column(Boolean, default=False)
    is_bestseller = Column(Boolean, default=False)
    
    status = Column(String(20), default=ProductStatus.DRAFT)
    
    view_count = Column(Integer, default=0)
    sales_count = Column(Integer, default=0)
    review_count = Column(Integer, default=0)
    average_rating = Column(Numeric(3, 2), default=0)
    
    tags = Column(JSON, default=list)
    
    meta_title = Column(String(200), nullable=True)
    meta_description = Column(String(500), nullable=True)
    meta_keywords = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    category = relationship("ProductCategory", back_populates="products")
    brand = relationship("ProductBrand", back_populates="products")
    skus = relationship("ProductSKU", back_populates="product", lazy="dynamic")
    cart_items = relationship("CartItem", back_populates="product", lazy="dynamic")
    order_items = relationship("OrderItem", back_populates="product", lazy="dynamic")
    recommendations = relationship("Recommendation", back_populates="product", lazy="dynamic")
    
    def __repr__(self):
        return f"<Product {self.name}>"

class ProductSKU(Base):
    __tablename__ = "product_skus"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    
    sku_code = Column(String(50), unique=True, index=True, nullable=False)
    
    name = Column(String(200), nullable=True)
    
    attributes = Column(JSON, default=dict)
    
    price = Column(Numeric(10, 2), nullable=False)
    sale_price = Column(Numeric(10, 2), nullable=True)
    cost_price = Column(Numeric(10, 2), nullable=True)
    
    stock_quantity = Column(Integer, default=0)
    low_stock_threshold = Column(Integer, default=5)
    
    weight = Column(Numeric(10, 2), nullable=True)
    
    image = Column(String(500), nullable=True)
    
    is_active = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    product = relationship("Product", back_populates="skus")
    
    def __repr__(self):
        return f"<ProductSKU {self.sku_code}>"
