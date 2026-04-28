from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_
import logging

from app.database import get_async_db
from app.models import Address
from app.schemas.address import (
    AddressResponse,
    AddressCreate,
    AddressUpdate
)
from app.schemas.common import ResponseModel, SuccessResponse
from app.core.dependencies import get_current_active_user

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/", response_model=ResponseModel[List[AddressResponse]])
async def get_addresses(
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Address).where(
            Address.user_id == current_user.id,
            Address.is_deleted == False
        ).order_by(Address.is_default.desc(), Address.updated_at.desc())
    )
    addresses = result.scalars().all()
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=[AddressResponse.model_validate(addr) for addr in addresses]
    )

@router.get("/{address_id}", response_model=ResponseModel[AddressResponse])
async def get_address(
    address_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Address).where(
            Address.id == address_id,
            Address.user_id == current_user.id,
            Address.is_deleted == False
        )
    )
    address = result.scalar_one_or_none()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="地址不存在"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=AddressResponse.model_validate(address)
    )

@router.get("/default", response_model=ResponseModel[AddressResponse])
async def get_default_address(
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Address).where(
            Address.user_id == current_user.id,
            Address.is_default == True,
            Address.is_deleted == False
        )
    )
    address = result.scalar_one_or_none()
    
    if not address:
        result = await db.execute(
            select(Address).where(
                Address.user_id == current_user.id,
                Address.is_deleted == False
            ).order_by(Address.updated_at.desc()).limit(1)
        )
        address = result.scalar_one_or_none()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="没有可用的收货地址"
        )
    
    return ResponseModel(
        success=True,
        code=200,
        message="获取成功",
        data=AddressResponse.model_validate(address)
    )

@router.post("/", response_model=ResponseModel[AddressResponse])
async def create_address(
    address_data: AddressCreate,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    full_address = f"{address_data.province}{address_data.city}{address_data.district}{address_data.street}{address_data.detail or ''}"
    
    address = Address(
        user_id=current_user.id,
        name=address_data.name,
        phone=address_data.phone,
        alternative_phone=address_data.alternative_phone,
        province=address_data.province,
        province_code=address_data.province_code,
        city=address_data.city,
        city_code=address_data.city_code,
        district=address_data.district,
        district_code=address_data.district_code,
        street=address_data.street,
        detail=address_data.detail,
        postal_code=address_data.postal_code,
        full_address=full_address,
        is_default=address_data.is_default,
        label=address_data.label
    )
    
    if address_data.is_default:
        await db.execute(
            update(Address).where(
                Address.user_id == current_user.id,
                Address.is_default == True
            ).values(is_default=False)
        )
    
    db.add(address)
    await db.commit()
    await db.refresh(address)
    
    return ResponseModel(
        success=True,
        code=200,
        message="地址创建成功",
        data=AddressResponse.model_validate(address)
    )

@router.put("/{address_id}", response_model=ResponseModel[AddressResponse])
async def update_address(
    address_id: int,
    address_data: AddressUpdate,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Address).where(
            Address.id == address_id,
            Address.user_id == current_user.id,
            Address.is_deleted == False
        )
    )
    address = result.scalar_one_or_none()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="地址不存在"
        )
    
    update_data = address_data.model_dump(exclude_unset=True)
    
    province = update_data.get('province', address.province)
    city = update_data.get('city', address.city)
    district = update_data.get('district', address.district)
    street = update_data.get('street', address.street)
    detail = update_data.get('detail', address.detail)
    
    if any([k in update_data for k in ['province', 'city', 'district', 'street', 'detail']]):
        full_address = f"{province}{city}{district}{street}{detail or ''}"
        update_data['full_address'] = full_address
    
    if update_data.get('is_default'):
        await db.execute(
            update(Address).where(
                Address.user_id == current_user.id,
                Address.is_default == True
            ).values(is_default=False)
        )
    
    for key, value in update_data.items():
        setattr(address, key, value)
    
    await db.commit()
    await db.refresh(address)
    
    return ResponseModel(
        success=True,
        code=200,
        message="地址更新成功",
        data=AddressResponse.model_validate(address)
    )

@router.put("/{address_id}/set-default", response_model=ResponseModel[SuccessResponse])
async def set_default_address(
    address_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Address).where(
            Address.id == address_id,
            Address.user_id == current_user.id,
            Address.is_deleted == False
        )
    )
    address = result.scalar_one_or_none()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="地址不存在"
        )
    
    await db.execute(
        update(Address).where(
            Address.user_id == current_user.id,
            Address.is_default == True
        ).values(is_default=False)
    )
    
    address.is_default = True
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="设置默认地址成功",
        data=SuccessResponse()
    )

@router.delete("/{address_id}", response_model=ResponseModel[SuccessResponse])
async def delete_address(
    address_id: int,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(
        select(Address).where(
            Address.id == address_id,
            Address.user_id == current_user.id,
            Address.is_deleted == False
        )
    )
    address = result.scalar_one_or_none()
    
    if not address:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="地址不存在"
        )
    
    address.is_deleted = True
    
    if address.is_default:
        other_result = await db.execute(
            select(Address).where(
                Address.user_id == current_user.id,
                Address.is_deleted == False,
                Address.id != address_id
            ).order_by(Address.updated_at.desc()).limit(1)
        )
        other_address = other_result.scalar_one_or_none()
        
        if other_address:
            other_address.is_default = True
    
    await db.commit()
    
    return ResponseModel(
        success=True,
        code=200,
        message="地址删除成功",
        data=SuccessResponse()
    )
