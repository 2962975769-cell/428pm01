from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_
import logging

from app.database import get_async_db
from app.models import Pet, PetBreed
from app.schemas.pet import (
    PetResponse,
    PetCreate,
    PetUpdate
)
from app.schemas.common import ResponseModel, SuccessResponse
from app.core.dependencies import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/", response_model=ResponseModel[List[PetResponse]])
async def get_pets(
    pet_type: Optional[str] = None,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    query = select(Pet).where(
        Pet.user_id == current_user.id
    )
    
    if pet_type:
        query = query.where(Pet.pet_type == pet_type)
    
    query = query.order_by(Pet.created_at.desc())
    
    result = await db.execute(query)
    pets = result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[PetResponse.model_validate(pet) for pet in pets]
    )

@router.get("/{pet_id}", response_model=ResponseModel[PetResponse])
async def get_pet(
    pet_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Pet).where(
            Pet.id == pet_id,
            Pet.user_id == current_user.id
        )
    )
    pet = result.scalar_one_or_none()
    
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物档案不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=PetResponse.model_validate(pet)
    )

@router.post("/", response_model=ResponseModel[PetResponse])
async def create_pet(
    pet_data: PetCreate,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    breed_name = None
    if pet_data.breed_id:
        breed_result = await db.execute(
            select(PetBreed).where(PetBreed.id == pet_data.breed_id)
        )
        breed = breed_result.scalar_one_or_none()
        if breed:
            breed_name = breed.breed_name
    
    pet = Pet(
        user_id=current_user.id,
        name=pet_data.name,
        pet_type=pet_data.pet_type,
        breed_id=pet_data.breed_id,
        breed_name=breed_name,
        gender=pet_data.gender,
        birthday=pet_data.birthday,
        weight=pet_data.weight,
        avatar=pet_data.avatar,
        description=pet_data.description,
        is_neutered=pet_data.is_neutered,
        is_vaccinated=pet_data.is_vaccinated
    )
    db.add(pet)
    await db.commit()
    await db.refresh(pet)
    
    return ResponseModel(
        success=True,
        code=200,
        message="宠物档案创建成功",
        data=PetResponse.model_validate(pet)
    )

@router.put("/{pet_id}", response_model=ResponseModel[PetResponse])
async def update_pet(
    pet_id: int,
    pet_data: PetUpdate,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Pet).where(
            Pet.id == pet_id,
            Pet.user_id == current_user.id
        )
    )
    pet = result.scalar_one_or_none()
    
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物档案不存在"
        )
    
    update_data = pet_data.model_dump(exclude_unset=True)
    
    if 'breed_id' in update_data and update_data['breed_id']:
        breed_result = await db.execute(
            select(PetBreed).where(PetBreed.id == update_data['breed_id'])
        )
        breed = breed_result.scalar_one_or_none()
        if breed:
            update_data['breed_name'] = breed.breed_name
    
    for key, value in update_data.items():
        setattr(pet, key, value)
    
    await db.commit()
    await db.refresh(pet)
    
    return ResponseModel(
        success=True,
        code=200,
        message="宠物档案更新成功",
        data=PetResponse.model_validate(pet)
    )

@router.delete("/{pet_id}", response_model=ResponseModel[SuccessResponse])
async def delete_pet(
    pet_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Pet).where(
            Pet.id == pet_id,
            Pet.user_id == current_user.id
        )
    )
    pet = result.scalar_one_or_none()
    
    if not pet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="宠物档案不存在"
        )
    
    await db.delete(pet)
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="宠物档案删除成功",
        data=SuccessResponse()
    )

@router.get("/breeds/{pet_type}", response_model=ResponseModel[List[dict]])
async def get_pet_breeds(
    pet_type: str,
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(PetBreed).where(
            PetBreed.pet_type == pet_type
        ).order_by(PetBreed.breed_name.asc())
    )
    breeds = result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[
            {
                "id": breed.id,
                "breed_name": breed.breed_name,
                "breed_name_en": breed.breed_name_en,
                "description": breed.description
            }
            for breed in breeds
        ]
    )
