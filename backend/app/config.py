from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache

class Settings(BaseSettings):
    APP_NAME: str = "宠物用品售卖系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/pet_shop"
    DATABASE_SYNC_URL: str = "postgresql://postgres:postgres@localhost:5432/pet_shop"
    
    REDIS_URL: str = "redis://localhost:6379/0"
    
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    
    MFA_SECRET_KEY: str = "your-mfa-secret-key-change-in-production"
    EMAIL_VERIFICATION_EXPIRE_HOURS: int = 24
    SMS_VERIFICATION_EXPIRE_MINUTES: int = 5
    
    EMAIL_HOST: str = "smtp.gmail.com"
    EMAIL_PORT: int = 587
    EMAIL_USER: str = "your-email@gmail.com"
    EMAIL_PASSWORD: str = "your-email-password"
    EMAIL_FROM: str = "your-email@gmail.com"
    
    SMS_API_KEY: str = "your-sms-api-key"
    SMS_API_SECRET: str = "your-sms-api-secret"
    
    PAYMENT_GATEWAY_URL: str = "https://api.payment-gateway.com"
    PAYMENT_GATEWAY_KEY: str = "your-payment-gateway-key"
    
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8080"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
