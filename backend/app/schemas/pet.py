from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime, date
from decimal import Decimal
from enum import Enum

class PetType(str, Enum):
    DOG = "dog"
    CAT = "cat"
    BIRD = "bird"
    FISH = "fish"
    HAMSTER = "hamster"
    RABBIT = "rabbit"
    OTHER = "other"

class PetGender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    UNKNOWN = "unknown"

class PetBase(BaseModel):
    name: str = Field(..., max_length=100)
    pet_type: str = Field(..., max_length=20)
    breed_id: Optional[int] = None
    breed_name: Optional[str] = Field(None, max_length=100)
    gender: str = Field(default=PetGender.UNKNOWN, max_length=20)
    birthday: Optional[date] = None
    weight: Optional[Decimal] = None
    avatar: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    is_neutered: bool = False
    is_vaccinated: bool = False

    class Config:
        from_attributes = True

class PetCreate(PetBase):
    pass

class PetUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    pet_type: Optional[str] = Field(None, max_length=20)
    breed_id: Optional[int] = None
    breed_name: Optional[str] = Field(None, max_length=100)
    gender: Optional[str] = Field(None, max_length=20)
    birthday: Optional[date] = None
    weight: Optional[Decimal] = None
    avatar: Optional[str] = Field(None, max_length=500)
    description: Optional[str] = None
    is_neutered: Optional[bool] = None
    is_vaccinated: Optional[bool] = None

    class Config:
        from_attributes = True

class PetResponse(PetBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
