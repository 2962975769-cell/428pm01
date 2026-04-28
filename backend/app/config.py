from pydantic_settings import BaseSettings
from typing import Optional, List
from functools import lru_cache
import secrets


class Settings(BaseSettings):
    APP_NAME: str = "宠物用品售卖系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    DATABASE_URL: str
    DATABASE_SYNC_URL: str
    
    REDIS_URL: str
    
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    MFA_SECRET_KEY: str
    EMAIL_VERIFICATION_EXPIRE_HOURS: int = 24
    SMS_VERIFICATION_EXPIRE_MINUTES: int = 5
    
    EMAIL_HOST: str = "smtp.gmail.com"
    EMAIL_PORT: int = 587
    EMAIL_USER: Optional[str] = None
    EMAIL_PASSWORD: Optional[str] = None
    EMAIL_FROM: Optional[str] = None
    
    SMS_API_KEY: Optional[str] = None
    SMS_API_SECRET: Optional[str] = None
    
    PAYMENT_GATEWAY_URL: str = "https://api.payment-gateway.com"
    PAYMENT_GATEWAY_KEY: Optional[str] = None
    
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173", "http://localhost:8080"]
    
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW_SECONDS: int = 60
    
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None
    
    COOKIE_SECURE: bool = True
    COOKIE_HTTPONLY: bool = True
    COOKIE_SAMESITE: str = "lax"
    COOKIE_DOMAIN: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    
    if settings.ENVIRONMENT == "production":
        if settings.SECRET_KEY == "your-secret-key-change-in-production":
            raise ValueError("在生产环境中必须设置 SECRET_KEY 环境变量")
        if settings.MFA_SECRET_KEY == "your-mfa-secret-key-change-in-production":
            raise ValueError("在生产环境中必须设置 MFA_SECRET_KEY 环境变量")
    
    return settings


def generate_secure_key(length: int = 32) -> str:
    return secrets.token_hex(length)


settings = get_settings()
