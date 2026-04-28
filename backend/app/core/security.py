from datetime import datetime, timedelta
from typing import Optional, Any
import secrets
import string
import base64
import hmac
import hashlib
import json

from passlib.context import CryptContext
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import pyotp

from app.config import settings
from app.database import get_async_db
from app.models import User
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

ALPHABET = string.ascii_uppercase + string.digits

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(subject: Any, expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"exp": expire, "sub": str(subject), "type": "access"}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def create_refresh_token(subject: Any, expires_delta: Optional[timedelta] = None) -> str:
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode = {"exp": expire, "sub": str(subject), "type": "refresh"}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

def generate_mfa_secret() -> str:
    return pyotp.random_base32()

def verify_mfa_token(secret: str, token: str) -> bool:
    totp = pyotp.TOTP(secret)
    return totp.verify(token, valid_window=1)

def generate_email_verification_token(email: str) -> str:
    payload = {
        "email": email,
        "exp": datetime.utcnow() + timedelta(hours=settings.EMAIL_VERIFICATION_EXPIRE_HOURS),
        "type": "email_verification"
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def verify_email_verification_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") == "email_verification":
            return payload.get("email")
        return None
    except JWTError:
        return None

def generate_sms_verification_code(length: int = 6) -> str:
    return ''.join(secrets.choice(string.digits) for _ in range(length))

def verify_sms_verification_code(stored_code: str, provided_code: str) -> bool:
    return stored_code == provided_code

def generate_secure_token(length: int = 32) -> str:
    return secrets.token_hex(length // 2)

def generate_order_no(prefix: str = "ORD") -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    random_part = ''.join(secrets.choice(ALPHABET) for _ in range(6))
    return f"{prefix}{timestamp}{random_part}"

def generate_payment_no(prefix: str = "PAY") -> str:
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")[:-3]
    random_part = ''.join(secrets.choice(ALPHABET) for _ in range(4))
    return f"{prefix}{timestamp}{random_part}"

def hash_string(data: str, secret: Optional[str] = None) -> str:
    if secret is None:
        secret = settings.SECRET_KEY
    h = hmac.new(secret.encode(), data.encode(), hashlib.sha256)
    return h.hexdigest()
