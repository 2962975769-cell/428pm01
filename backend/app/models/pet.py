from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Date, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from app.database import Base

class PetType(str, enum.Enum):
    DOG = "dog"
    CAT = "cat"
    BIRD = "bird"
    FISH = "fish"
    HAMSTER = "hamster"
    RABBIT = "rabbit"
    OTHER = "other"

class PetGender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    UNKNOWN = "unknown"

class PetBreed(Base):
    __tablename__ = "pet_breeds"

    id = Column(Integer, primary_key=True, index=True)
    pet_type = Column(String(20), nullable=False)
    breed_name = Column(String(100), nullable=False)
    breed_name_en = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<PetBreed {self.breed_name}>"

class Pet(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    name = Column(String(100), nullable=False)
    pet_type = Column(String(20), nullable=False)
    breed_id = Column(Integer, ForeignKey("pet_breeds.id"), nullable=True)
    breed_name = Column(String(100), nullable=True)
    
    gender = Column(String(20), default=PetGender.UNKNOWN)
    birthday = Column(Date, nullable=True)
    weight = Column(Numeric(5, 2), nullable=True)
    
    avatar = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    
    is_neutered = Column(Boolean, default=False)
    is_vaccinated = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="pets")
    
    def __repr__(self):
        return f"<Pet {self.name}>"
