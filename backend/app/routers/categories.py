from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import logging

from app.database import get_async_db
from app.models import ProductCategory
from app.schemas.product import (
    CategoryResponse,
    CategoryCreate,
    CategoryUpdate
)
from app.schemas.common import ResponseModel, SuccessResponse
from app.core.dependencies import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/", response_model=ResponseModel[List[CategoryResponse]])
async def get_categories(
    parent_id: Optional[int] = None,
    include_children: bool = True,
    db: AsyncSession = Depends(get_async_db)
):
    query = select(ProductCategory).where(ProductCategory.is_active == True)
    
    if parent_id is not None:
        query = query.where(ProductCategory.parent_id == parent_id)
    else:
        query = query.where(ProductCategory.parent_id == None)
    
    if include_children:
        query = query.options(selectinload(ProductCategory.children))
    
    query = query.order_by(ProductCategory.sort_order.asc())
    
    result = await db.execute(query)
    categories = result.scalars().unique().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[CategoryResponse.model_validate(cat) for cat in categories]
    )

@router.get("/{category_id}", response_model=ResponseModel[CategoryResponse])
async def get_category(
    category_id: int,
    include_children: bool = True,
    db: AsyncSession = Depends(get_async_db)
):
    query = select(ProductCategory).where(ProductCategory.id == category_id)
    
    if include_children:
        query = query.options(selectinload(ProductCategory.children))
    
    result = await db.execute(query)
    category = result.scalar_one_or_none()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=CategoryResponse.model_validate(category)
    )

@router.get("/slug/{slug}", response_model=ResponseModel[CategoryResponse])
async def get_category_by_slug(
    slug: str,
    include_children: bool = True,
    db: AsyncSession = Depends(get_async_db)
):
    query = select(ProductCategory).where(ProductCategory.slug == slug)
    
    if include_children:
        query = query.options(selectinload(ProductCategory.children))
    
    result = await db.execute(query)
    category = result.scalar_one_or_none()
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=CategoryResponse.model_validate(category)
    )

@router.get("/pet-type/{pet_type}", response_model=ResponseModel[List[CategoryResponse]])
async def get_categories_by_pet_type(
    pet_type: str,
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(ProductCategory).where(
            ProductCategory.is_active == True,
            ProductCategory.pet_types.contains([pet_type])
        ).order_by(ProductCategory.sort_order.asc())
    )
    categories = result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[CategoryResponse.model_validate(cat) for cat in categories]
    )
