from typing import Optional
from pydantic import BaseModel, EmailStr, Field, validator
from datetime import datetime, date
from enum import Enum

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    phone: Optional[str] = Field(None, pattern=r'^1[3-9]\d{9}$')
    nickname: Optional[str] = Field(None, max_length=50)
    avatar: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[date] = None
    preferred_language: str = "zh-CN"

    class Config:
        from_attributes = True

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=128)
    confirm_password: str = Field(..., min_length=6, max_length=128)

    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('密码不匹配')
        return v

class UserUpdate(BaseModel):
    nickname: Optional[str] = Field(None, max_length=50)
    avatar: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[date] = None
    preferred_language: Optional[str] = None
    phone: Optional[str] = Field(None, pattern=r'^1[3-9]\d{9}$')

    class Config:
        from_attributes = True

class UserResponse(UserBase):
    id: int
    role: UserRole
    status: UserStatus
    mfa_enabled: bool
    email_verified: bool
    phone_verified: bool
    points_balance: int
    membership_level_id: Optional[int]
    last_login_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str
    mfa_code: Optional[str] = None

    class Config:
        from_attributes = True

class UserLoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse
    mfa_required: bool = False

    class Config:
        from_attributes = True

class UserRegister(UserBase):
    password: str = Field(..., min_length=6, max_length=128)
    confirm_password: str = Field(..., min_length=6, max_length=128)
    verification_code: Optional[str] = None

    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('密码不匹配')
        return v

class MFAVerifyRequest(BaseModel):
    mfa_code: str

    class Config:
        from_attributes = True

class MFASetupResponse(BaseModel):
    secret: str
    qr_code_url: str
    backup_codes: list[str]

    class Config:
        from_attributes = True

class PasswordChangeRequest(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=6, max_length=128)
    confirm_password: str = Field(..., min_length=6, max_length=128)

    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('密码不匹配')
        return v

class PasswordResetRequest(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    verification_code: str
    new_password: str = Field(..., min_length=6, max_length=128)
    confirm_password: str = Field(..., min_length=6, max_length=128)

    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('密码不匹配')
        return v
