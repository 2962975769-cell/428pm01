import redis.asyncio as redis
from typing import Optional, Any
import json
from datetime import timedelta

from app.config import settings


class RedisService:
    def __init__(self):
        self.redis_url = settings.REDIS_URL
        self._client: Optional[redis.Redis] = None
    
    async def get_client(self) -> redis.Redis:
        if self._client is None:
            self._client = redis.from_url(
                self.redis_url,
                encoding="utf-8",
                decode_responses=True,
                socket_connect_timeout=5,
                socket_keepalive=True,
                retry_on_timeout=True
            )
        return self._client
    
    async def close(self):
        if self._client is not None:
            await self._client.close()
            self._client = None
    
    async def get(self, key: str) -> Optional[str]:
        client = await self.get_client()
        return await client.get(key)
    
    async def set(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        client = await self.get_client()
        if expire:
            return await client.setex(key, expire, value)
        return await client.set(key, value)
    
    async def delete(self, key: str) -> int:
        client = await self.get_client()
        return await client.delete(key)
    
    async def exists(self, key: str) -> bool:
        client = await self.get_client()
        return await client.exists(key) > 0
    
    async def expire(self, key: str, seconds: int) -> bool:
        client = await self.get_client()
        return await client.expire(key, seconds)
    
    async def ttl(self, key: str) -> int:
        client = await self.get_client()
        return await client.ttl(key)
    
    async def set_json(self, key: str, value: Any, expire: Optional[int] = None) -> bool:
        json_value = json.dumps(value, ensure_ascii=False)
        return await self.set(key, json_value, expire)
    
    async def get_json(self, key: str) -> Optional[Any]:
        value = await self.get(key)
        if value is None:
            return None
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return None
    
    async def increment(self, key: str, amount: int = 1) -> int:
        client = await self.get_client()
        return await client.incrby(key, amount)
    
    async def decrement(self, key: str, amount: int = 1) -> int:
        client = await self.get_client()
        return await client.decrby(key, amount)
    
    async def get_rate_limit(self, key: str, limit: int, window: int) -> tuple[bool, int, int]:
        client = await self.get_client()
        current = await client.incr(key)
        if current == 1:
            await client.expire(key, window)
        
        remaining = max(0, limit - current)
        reset = await client.ttl(key)
        
        return current <= limit, remaining, reset


redis_service = RedisService()


class VerificationCodeService:
    PREFIX_SMS = "verification:sms:"
    PREFIX_EMAIL = "verification:email:"
    PREFIX_PASSWORD_RESET = "verification:password_reset:"
    
    def __init__(self, redis: RedisService = redis_service):
        self.redis = redis
    
    async def generate_code(self, length: int = 6) -> str:
        import secrets
        return ''.join(secrets.choice('0123456789') for _ in range(length))
    
    async def create_sms_code(self, phone: str, code: Optional[str] = None, expire_minutes: int = 5) -> str:
        if code is None:
            code = await self.generate_code()
        
        key = f"{self.PREFIX_SMS}{phone}"
        expire_seconds = expire_minutes * 60
        
        await self.redis.set(key, code, expire_seconds)
        
        return code
    
    async def verify_sms_code(self, phone: str, code: str, delete_after_verify: bool = True) -> bool:
        key = f"{self.PREFIX_SMS}{phone}"
        stored_code = await self.redis.get(key)
        
        if stored_code is None:
            return False
        
        if stored_code != code:
            return False
        
        if delete_after_verify:
            await self.redis.delete(key)
        
        return True
    
    async def create_email_code(self, email: str, code: Optional[str] = None, expire_hours: int = 24) -> str:
        import secrets
        if code is None:
            code = secrets.token_urlsafe(32)
        
        key = f"{self.PREFIX_EMAIL}{email}"
        expire_seconds = expire_hours * 60 * 60
        
        await self.redis.set(key, code, expire_seconds)
        
        return code
    
    async def verify_email_code(self, email: str, code: str, delete_after_verify: bool = True) -> bool:
        key = f"{self.PREFIX_EMAIL}{email}"
        stored_code = await self.redis.get(key)
        
        if stored_code is None:
            return False
        
        if stored_code != code:
            return False
        
        if delete_after_verify:
            await self.redis.delete(key)
        
        return True
    
    async def create_password_reset_token(self, user_id: int, expire_hours: int = 1) -> str:
        import secrets
        token = secrets.token_urlsafe(32)
        
        key = f"{self.PREFIX_PASSWORD_RESET}{token}"
        expire_seconds = expire_hours * 60 * 60
        
        data = {"user_id": user_id, "used": False}
        await self.redis.set_json(key, data, expire_seconds)
        
        return token
    
    async def verify_password_reset_token(self, token: str) -> Optional[int]:
        key = f"{self.PREFIX_PASSWORD_RESET}{token}"
        data = await self.redis.get_json(key)
        
        if data is None:
            return None
        
        if data.get("used", False):
            return None
        
        return data.get("user_id")
    
    async def mark_password_reset_token_used(self, token: str) -> bool:
        key = f"{self.PREFIX_PASSWORD_RESET}{token}"
        data = await self.redis.get_json(key)
        
        if data is None:
            return False
        
        data["used"] = True
        await self.redis.set_json(key, data)
        
        return True
    
    async def delete_code(self, key_type: str, identifier: str) -> bool:
        prefix_map = {
            "sms": self.PREFIX_SMS,
            "email": self.PREFIX_EMAIL,
        }
        prefix = prefix_map.get(key_type)
        if not prefix:
            return False
        
        key = f"{prefix}{identifier}"
        return await self.redis.delete(key) > 0


verification_code_service = VerificationCodeService()


class RateLimitService:
    PREFIX_RATE_LIMIT = "rate_limit:"
    
    def __init__(self, redis: RedisService = redis_service):
        self.redis = redis
    
    async def check_rate_limit(
        self,
        key: str,
        limit: int = settings.RATE_LIMIT_REQUESTS,
        window: int = settings.RATE_LIMIT_WINDOW_SECONDS
    ) -> tuple[bool, int, int]:
        redis_key = f"{self.PREFIX_RATE_LIMIT}{key}"
        return await self.redis.get_rate_limit(redis_key, limit, window)
    
    async def check_login_rate_limit(self, identifier: str) -> tuple[bool, int, int]:
        key = f"login:{identifier}"
        return await self.check_rate_limit(key, limit=5, window=300)
    
    async def check_sms_rate_limit(self, phone: str) -> tuple[bool, int, int]:
        key = f"sms:{phone}"
        return await self.check_rate_limit(key, limit=3, window=300)
    
    async def check_password_reset_rate_limit(self, identifier: str) -> tuple[bool, int, int]:
        key = f"password_reset:{identifier}"
        return await self.check_rate_limit(key, limit=3, window=3600)


rate_limit_service = RateLimitService()
