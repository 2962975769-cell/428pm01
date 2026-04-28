from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import logging

from app.database import get_async_db
from app.models import ProductBrand
from app.schemas.product import (
    BrandResponse,
    BrandCreate,
    BrandUpdate
)
from app.schemas.common import ResponseModel, SuccessResponse

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/", response_model=ResponseModel[List[BrandResponse]])
async def get_brands(
    is_active: Optional[bool] = True,
    db: AsyncSession = Depends(get_async_db)
):
    query = select(ProductBrand)
    
    if is_active is not None:
        query = query.where(ProductBrand.is_active == is_active)
    
    query = query.order_by(ProductBrand.sort_order.asc())
    
    result = await db.execute(query)
    brands = result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[BrandResponse.model_validate(brand) for brand in brands]
    )

@router.get("/{brand_id}", response_model=ResponseModel[BrandResponse])
async def get_brand(
    brand_id: int,
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(ProductBrand).where(ProductBrand.id == brand_id)
    )
    brand = result.scalar_one_or_none()
    
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="品牌不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=BrandResponse.model_validate(brand)
    )

@router.get("/slug/{slug}", response_model=ResponseModel[BrandResponse])
async def get_brand_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(ProductBrand).where(ProductBrand.slug == slug)
    )
    brand = result.scalar_one_or_none()
    
    if not brand:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="品牌不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=BrandResponse.model_validate(brand)
    )
