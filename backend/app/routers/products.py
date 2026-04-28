from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_, func
from sqlalchemy.orm import selectinload
from decimal import Decimal
import logging

from app.database import get_async_db
from app.models import Product, ProductCategory, ProductBrand, ProductSKU, ProductStatus
from app.schemas.product import (
    ProductResponse,
    ProductListResponse,
    ProductSearchParams,
    CategoryResponse,
    BrandResponse,
    SKUResponse
)
from app.schemas.common import ResponseModel, PaginatedResponse, PaginationParams
from app.core.dependencies import get_current_user, get_current_active_user
from app.models.recommendation import UserBehavior, Recommendation

logger = logging.getLogger(__name__)

router = APIRouter()

async def record_user_behavior(
    db: AsyncSession,
    user_id: Optional[int],
    product_id: int,
    behavior_type: str,
    **kwargs
):
    if user_id:
        behavior = UserBehavior(
            user_id=user_id,
            product_id=product_id,
            behavior_type=behavior_type,
            **kwargs
        )
        db.add(behavior)
        await db.commit()

@router.get("/", response_model=PaginatedResponse[ProductListResponse])
async def get_products(
    search_params: ProductSearchParams = Depends(),
    db: AsyncSession = Depends(get_async_db),
    current_user: Optional[object] = Depends(get_current_user)
):
    query = select(Product).where(Product.status == ProductStatus.ACTIVE)
    
    if search_params.keyword:
        query = query.where(
            or_(
                Product.name.contains(search_params.keyword),
                Product.description.contains(search_params.keyword),
                Product.short_description.contains(search_params.keyword)
            )
        )
    
    if search_params.category_id:
        category_result = await db.execute(
            select(ProductCategory).where(ProductCategory.id == search_params.category_id)
        )
        category = category_result.scalar_one_or_none()
        if category:
            category_ids = [category.id]
            for child in category.children:
                category_ids.append(child.id)
            query = query.where(Product.category_id.in_(category_ids))
    
    if search_params.brand_id:
        query = query.where(Product.brand_id == search_params.brand_id)
    
    if search_params.min_price:
        query = query.where(Product.sale_price >= search_params.min_price)
    
    if search_params.max_price:
        query = query.where(Product.sale_price <= search_params.max_price)
    
    if search_params.pet_type:
        query = query.where(Product.suitable_pet_types.contains([search_params.pet_type]))
    
    if search_params.pet_breed:
        query = query.where(Product.suitable_pet_breeds.contains([search_params.pet_breed]))
    
    if search_params.is_featured:
        query = query.where(Product.is_featured == True)
    
    if search_params.is_new:
        query = query.where(Product.is_new == True)
    
    if search_params.is_bestseller:
        query = query.where(Product.is_bestseller == True)
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    if search_params.sort_by:
        sort_column = getattr(Product, search_params.sort_by, Product.created_at)
        if search_params.sort_order == "desc":
            sort_column = sort_column.desc()
        query = query.order_by(sort_column)
    else:
        query = query.order_by(Product.created_at.desc())
    
    offset = (search_params.page - 1) * search_params.page_size
    query = query.offset(offset).limit(search_params.page_size)
    
    result = await db.execute(query.options(
        selectinload(Product.category),
        selectinload(Product.brand)
    ))
    products = result.scalars().unique().all()
    
    product_responses = []
    for product in products:
        product_dict = {
            **ProductListResponse.model_validate(product).model_dump(),
            "category_name": product.category.name if product.category else None,
            "brand_name": product.brand.name if product.brand else None
        }
        product_responses.append(ProductListResponse(**product_dict))
    
    total_pages = (total + search_params.page_size - 1) // search_params.page_size
    
    return PaginatedResponse(
        success=True,
        code=200,
        message="获取成功",
        data=product_responses,
        total=total,
        page=search_params.page,
        page_size=search_params.page_size,
        total_pages=total_pages
    )

@router.get("/{product_id}", response_model=ResponseModel[ProductResponse])
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_async_db),
    current_user: Optional[object] = Depends(get_current_user)
):
    result = await db.execute(
        select(Product).options(
            selectinload(Product.category),
            selectinload(Product.brand),
            selectinload(Product.skus)
        ).where(Product.id == product_id)
    )
    product = result.scalar_one_or_none()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )
    
    if product.status != ProductStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品已下架"
        )
    
    product.view_count += 1
    await db.commit()
    
    user_id = current_user.id if current_user else None
    await record_user_behavior(db, user_id, product_id, "view")
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=ProductResponse.model_validate(product)
    )

@router.get("/{product_id}/skus", response_model=ResponseModel[List[SKUResponse]])
async def get_product_skus(
    product_id: int,
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(ProductSKU).where(
            ProductSKU.product_id == product_id,
            ProductSKU.is_active == True
        )
    )
    skus = result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[SKUResponse.model_validate(sku) for sku in skus]
    )

@router.get("/recommendations/personalized", response_model=ResponseModel[List[ProductListResponse]])
async def get_personalized_recommendations(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_async_db),
    current_user: Optional[object] = Depends(get_current_user)
):
    if not current_user:
        result = await db.execute(
            select(Product).options(
                selectinload(Product.category),
                selectinload(Product.brand)
            ).where(
                Product.status == ProductStatus.ACTIVE,
                Product.is_featured == True
            ).order_by(Product.sales_count.desc()).limit(limit)
        )
        products = result.scalars().unique().all()
    else:
        rec_result = await db.execute(
            select(Recommendation).where(
                Recommendation.user_id == current_user.id,
                Recommendation.is_used == False
            ).order_by(Recommendation.score.desc()).limit(limit)
        )
        recommendations = rec_result.scalars().all()
        
        if recommendations:
            product_ids = []
            for rec in recommendations:
                product_ids.extend(rec.recommended_products)
            
            if product_ids:
                result = await db.execute(
                    select(Product).options(
                        selectinload(Product.category),
                        selectinload(Product.brand)
                    ).where(
                        Product.id.in_(product_ids[:limit]),
                        Product.status == ProductStatus.ACTIVE
                    )
                )
                products = result.scalars().unique().all()
            else:
                products = []
        else:
            result = await db.execute(
                select(Product).options(
                    selectinload(Product.category),
                    selectinload(Product.brand)
                ).where(
                    Product.status == ProductStatus.ACTIVE
                ).order_by(Product.sales_count.desc()).limit(limit)
            )
            products = result.scalars().unique().all()
    
    product_responses = []
    for product in products:
        product_dict = {
            **ProductListResponse.model_validate(product).model_dump(),
            "category_name": product.category.name if product.category else None,
            "brand_name": product.brand.name if product.brand else None
        }
        product_responses.append(ProductListResponse(**product_dict))
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=product_responses
    )

@router.get("/related/{product_id}", response_model=ResponseModel[List[ProductListResponse]])
async def get_related_products(
    product_id: int,
    limit: int = Query(10, ge=1, le=50),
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
    
    query = select(Product).options(
        selectinload(Product.category),
        selectinload(Product.brand)
    ).where(
        Product.id != product_id,
        Product.status == ProductStatus.ACTIVE,
        or_(
            Product.category_id == product.category_id,
            Product.brand_id == product.brand_id
        )
    ).order_by(Product.sales_count.desc()).limit(limit)
    
    result = await db.execute(query)
    products = result.scalars().unique().all()
    
    product_responses = []
    for p in products:
        product_dict = {
            **ProductListResponse.model_validate(p).model_dump(),
            "category_name": p.category.name if p.category else None,
            "brand_name": p.brand.name if p.brand else None
        }
        product_responses.append(ProductListResponse(**product_dict))
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=product_responses
    )

@router.get("/bestsellers", response_model=ResponseModel[List[ProductListResponse]])
async def get_bestsellers(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Product).options(
            selectinload(Product.category),
            selectinload(Product.brand)
        ).where(
            Product.status == ProductStatus.ACTIVE
        ).order_by(Product.sales_count.desc()).limit(limit)
    )
    products = result.scalars().unique().all()
    
    product_responses = []
    for product in products:
        product_dict = {
            **ProductListResponse.model_validate(product).model_dump(),
            "category_name": product.category.name if product.category else None,
            "brand_name": product.brand.name if product.brand else None
        }
        product_responses.append(ProductListResponse(**product_dict))
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=product_responses
    )

@router.get("/new-arrivals", response_model=ResponseModel[List[ProductListResponse]])
async def get_new_arrivals(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Product).options(
            selectinload(Product.category),
            selectinload(Product.brand)
        ).where(
            Product.status == ProductStatus.ACTIVE,
            Product.is_new == True
        ).order_by(Product.created_at.desc()).limit(limit)
    )
    products = result.scalars().unique().all()
    
    product_responses = []
    for product in products:
        product_dict = {
            **ProductListResponse.model_validate(product).model_dump(),
            "category_name": product.category.name if product.category else None,
            "brand_name": product.brand.name if product.brand else None
        }
        product_responses.append(ProductListResponse(**product_dict))
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=product_responses
    )
