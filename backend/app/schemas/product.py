from typing import Optional, List, Any
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal

class ProductStatus(str):
    DRAFT = "draft"
    ACTIVE = "active"
    INACTIVE = "inactive"
    OUT_OF_STOCK = "out_of_stock"
    DISCONTINUED = "discontinued"

class CategoryBase(BaseModel):
    name: str = Field(..., max_length=100)
    name_en: Optional[str] = Field(None, max_length=100)
    slug: str = Field(..., max_length=100)
    description: Optional[str] = None
    icon: Optional[str] = None
    image: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: int = 0
    is_active: bool = True
    pet_types: List[str] = []

    class Config:
        from_attributes = True

class CategoryCreate(CategoryBase):
    pass

class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    name_en: Optional[str] = Field(None, max_length=100)
    slug: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    icon: Optional[str] = None
    image: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None
    pet_types: Optional[List[str]] = None

    class Config:
        from_attributes = True

class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime
    updated_at: datetime
    children: List['CategoryResponse'] = []

    class Config:
        from_attributes = True

class BrandBase(BaseModel):
    name: str = Field(..., max_length=100)
    name_en: Optional[str] = Field(None, max_length=100)
    slug: str = Field(..., max_length=100)
    description: Optional[str] = None
    logo: Optional[str] = None
    website: Optional[str] = None
    country: Optional[str] = None
    is_active: bool = True
    sort_order: int = 0

    class Config:
        from_attributes = True

class BrandCreate(BrandBase):
    pass

class BrandUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    name_en: Optional[str] = Field(None, max_length=100)
    slug: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    logo: Optional[str] = None
    website: Optional[str] = None
    country: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None

    class Config:
        from_attributes = True

class BrandResponse(BrandBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class SKUBase(BaseModel):
    sku_code: str = Field(..., max_length=50)
    name: Optional[str] = Field(None, max_length=200)
    attributes: dict = {}
    price: Decimal = Field(..., gt=0)
    sale_price: Optional[Decimal] = None
    cost_price: Optional[Decimal] = None
    stock_quantity: int = 0
    low_stock_threshold: int = 5
    weight: Optional[Decimal] = None
    image: Optional[str] = None
    is_active: bool = True

    class Config:
        from_attributes = True

class SKUCreate(SKUBase):
    pass

class SKUUpdate(BaseModel):
    sku_code: Optional[str] = None
    name: Optional[str] = None
    attributes: Optional[dict] = None
    price: Optional[Decimal] = None
    sale_price: Optional[Decimal] = None
    cost_price: Optional[Decimal] = None
    stock_quantity: Optional[int] = None
    low_stock_threshold: Optional[int] = None
    weight: Optional[Decimal] = None
    image: Optional[str] = None
    is_active: Optional[bool] = None

    class Config:
        from_attributes = True

class SKUResponse(SKUBase):
    id: int
    product_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ProductBase(BaseModel):
    name: str = Field(..., max_length=200)
    name_en: Optional[str] = Field(None, max_length=200)
    slug: str = Field(..., max_length=200)
    sku: str = Field(..., max_length=50)
    category_id: int
    brand_id: Optional[int] = None
    description: Optional[str] = None
    short_description: Optional[str] = Field(None, max_length=500)
    base_price: Decimal = Field(..., gt=0)
    sale_price: Optional[Decimal] = None
    cost_price: Optional[Decimal] = None
    stock_quantity: int = 0
    low_stock_threshold: int = 10
    weight: Optional[Decimal] = None
    dimensions: dict = {}
    main_image: Optional[str] = None
    images: List[str] = []
    attributes: dict = {}
    specifications: List[dict] = []
    suitable_pet_types: List[str] = []
    suitable_pet_breeds: List[str] = []
    suitable_pet_ages: List[str] = []
    is_featured: bool = False
    is_new: bool = False
    is_bestseller: bool = False
    status: str = ProductStatus.DRAFT
    tags: List[str] = []
    meta_title: Optional[str] = Field(None, max_length=200)
    meta_description: Optional[str] = Field(None, max_length=500)
    meta_keywords: Optional[str] = Field(None, max_length=500)

    class Config:
        from_attributes = True

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    name_en: Optional[str] = None
    slug: Optional[str] = None
    category_id: Optional[int] = None
    brand_id: Optional[int] = None
    description: Optional[str] = None
    short_description: Optional[str] = None
    base_price: Optional[Decimal] = None
    sale_price: Optional[Decimal] = None
    cost_price: Optional[Decimal] = None
    stock_quantity: Optional[int] = None
    low_stock_threshold: Optional[int] = None
    weight: Optional[Decimal] = None
    dimensions: Optional[dict] = None
    main_image: Optional[str] = None
    images: Optional[List[str]] = None
    attributes: Optional[dict] = None
    specifications: Optional[List[dict]] = None
    suitable_pet_types: Optional[List[str]] = None
    suitable_pet_breeds: Optional[List[str]] = None
    suitable_pet_ages: Optional[List[str]] = None
    is_featured: Optional[bool] = None
    is_new: Optional[bool] = None
    is_bestseller: Optional[bool] = None
    status: Optional[str] = None
    tags: Optional[List[str]] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None

    class Config:
        from_attributes = True

class ProductResponse(ProductBase):
    id: int
    view_count: int
    sales_count: int
    review_count: int
    average_rating: Optional[Decimal]
    created_at: datetime
    updated_at: datetime
    category: Optional[CategoryResponse] = None
    brand: Optional[BrandResponse] = None
    skus: List[SKUResponse] = []

    class Config:
        from_attributes = True

class ProductListResponse(ProductBase):
    id: int
    view_count: int
    sales_count: int
    review_count: int
    average_rating: Optional[Decimal]
    created_at: datetime
    category_name: Optional[str] = None
    brand_name: Optional[str] = None

    class Config:
        from_attributes = True

class ProductSearchParams(BaseModel):
    keyword: Optional[str] = None
    category_id: Optional[int] = None
    category_slug: Optional[str] = None
    brand_id: Optional[int] = None
    brand_slug: Optional[str] = None
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    pet_type: Optional[str] = None
    pet_breed: Optional[str] = None
    pet_age: Optional[str] = None
    is_featured: Optional[bool] = None
    is_new: Optional[bool] = None
    is_bestseller: Optional[bool] = None
    status: Optional[str] = None
    tags: Optional[List[str]] = None
    sort_by: Optional[str] = "created_at"
    sort_order: Optional[str] = "desc"
    page: int = 1
    page_size: int = 20

    class Config:
        from_attributes = True

CategoryResponse.model_rebuild()
