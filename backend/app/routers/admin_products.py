from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_, func, desc
import logging

from app.database import get_async_db
from app.models import (
    Product, ProductCategory, ProductBrand, ProductSKU, ProductStatus
)
from app.schemas.product import (
    ProductResponse,
    ProductCreate,
    ProductUpdate,
    CategoryResponse,
    CategoryCreate,
    CategoryUpdate,
    BrandResponse,
    BrandCreate,
    BrandUpdate,
    SKUResponse,
    SKUCreate,
    SKUUpdate
)
from app.schemas.common import ResponseModel, SuccessResponse, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_admin_user, require_permission

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/products", response_model=PaginatedResponse[ProductResponse])
async def get_products_admin(
    keyword: Optional[str] = None,
    category_id: Optional[int] = None,
    brand_id: Optional[int] = None,
    status: Optional[str] = None,
    low_stock: Optional[bool] = None,
    pagination: PaginationParams = Depends(),
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(Product)
    
    if keyword:
        query = query.where(
            or_(
                Product.name.contains(keyword),
                Product.sku.contains(keyword),
                Product.description.contains(keyword)
            )
        )
    
    if category_id:
        query = query.where(Product.category_id == category_id)
    
    if brand_id:
        query = query.where(Product.brand_id == brand_id)
    
    if status:
        query = query.where(Product.status == status)
    
    if low_stock:
        query = query.where(Product.stock_quantity <= Product.low_stock_threshold)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    query = query.order_by(desc(Product.created_at))
    offset = (pagination.page - 1) * pagination.page_size
    query = query.offset(offset).limit(pagination.page_size)
    
    result = await db.execute(query.options(
        selectinload(Product.category),
        selectinload(Product.brand),
        selectinload(Product.skus)
    ))
    products = result.scalars().unique().all()
    
    total_pages = (total + pagination.page_size - 1) // pagination.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=[ProductResponse.model_validate(p) for p in products],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=total_pages
    )

@router.post("/products", response_model=ResponseModel[ProductResponse])
async def create_product_admin(
    product_data: ProductCreate,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    existing = await db.execute(
        select(Product).where(
            or_(
                Product.sku == product_data.sku,
                Product.slug == product_data.slug
            )
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SKU或Slug已存在"
        )
    
    product = Product(**product_data.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product)
    
    result = await db.execute(
        select(Product).options(
            selectinload(Product.category),
            selectinload(Product.brand),
            selectinload(Product.skus)
        ).where(Product.id == product.id)
    )
    product = result.scalar_one_or_none()
    
    return ResponseModel(
        success=True,
        code=200,
        message="商品创建成功",
        data=ProductResponse.model_validate(product)
    )

@router.put("/products/{product_id}", response_model=ResponseModel[ProductResponse])
async def update_product_admin(
    product_id: int,
    product_data: ProductUpdate,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    update_data = product_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)
    
    await db.commit()
    
    result = await db.execute(
        select(Product).options(
            selectinload(Product.category),
            selectinload(Product.brand),
            selectinload(Product.skus)
        ).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    
    return ResponseModel(
        success=True,
        code=200,
        message="商品更新成功",
        data=ProductResponse.model_validate(product)
    )

@router.delete("/products/{product_id}", response_model=ResponseModel[SuccessResponse])
async def delete_product_admin(
    product_id: int,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    product.status = ProductStatus.DISCONTINUED
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="商品已下架",
        data=SuccessResponse()
    )

@router.get("/products/low-stock", response_model=ResponseModel[List[ProductResponse]])
async def get_low_stock_products(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Product).options(
            selectinload(Product.category),
            selectinload(Product.brand)
        ).where(
            Product.stock_quantity <= Product.low_stock_threshold,
            Product.status != ProductStatus.DISCONTINUED
        ).order_by(Product.stock_quantity.asc())
    )
    products = result.scalars().unique().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[ProductResponse.model_validate(p) for p in products]
    )

@router.post("/products/{product_id}/skus", response_model=ResponseModel[SKUResponse])
async def create_sku_admin(
    product_id: int,
    sku_data: SKUCreate,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    product_result = await db.execute(
        select(Product).where(Product.id == product_id)
    )
    product = product_result.scalar_one_or_none()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    existing = await db.execute(
        select(ProductSKU).where(ProductSKU.sku_code == sku_data.sku_code)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SKU编码已存在"
        )
    
    sku = ProductSKU(product_id=product_id, **sku_data.model_dump())
    db.add(sku)
    await db.commit()
    await db.refresh(sku)
    
    return ResponseModel(
        success=True,
        code=200,
        message="SKU创建成功",
        data=SKUResponse.model_validate(sku)
    )

@router.get("/categories", response_model=ResponseModel[List[CategoryResponse]])
async def get_categories_admin(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(ProductCategory).options(
            selectinload(ProductCategory.children)
        ).where(ProductCategory.parent_id == None).order_by(ProductCategory.sort_order.asc())
    )
    categories = result.scalars().unique().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[CategoryResponse.model_validate(c) for c in categories]
    )

@router.post("/categories", response_model=ResponseModel[CategoryResponse])
async def create_category_admin(
    category_data: CategoryCreate,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    existing = await db.execute(
        select(ProductCategory).where(ProductCategory.slug == category_data.slug)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slug已存在"
        )
    
    category = ProductCategory(**category_data.model_dump())
    db.add(category)
    await db.commit()
    await db.refresh(category)
    
    return ResponseModel(
        success=True,
        code=200,
        message="分类创建成功",
        data=CategoryResponse.model_validate(category)
    )

@router.get("/brands", response_model=ResponseModel[List[BrandResponse]])
async def get_brands_admin(
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(ProductBrand).order_by(ProductBrand.sort_order.asc())
    )
    brands = result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[BrandResponse.model_validate(b) for b in brands]
    )

@router.post("/brands", response_model=ResponseModel[BrandResponse])
async def create_brand_admin(
    brand_data: BrandCreate,
    current_admin = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_async_db)
):
    existing = await db.execute(
        select(ProductBrand).where(ProductBrand.slug == brand_data.slug)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Slug已存在"
        )
    
    brand = ProductBrand(**brand_data.model_dump())
    db.add(brand)
    await db.commit()
    await db.refresh(brand)
    
    return ResponseModel(
        success=True,
        code=200,
        message="品牌创建成功",
        data=BrandResponse.model_validate(brand)
    )
