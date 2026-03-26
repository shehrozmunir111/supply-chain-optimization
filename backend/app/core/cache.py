import json
import redis.asyncio as redis
from typing import Optional, Any
from functools import wraps
import hashlib
from app.core.config import settings


class CacheService:
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self._connected = False

    async def connect(self):
        if not self._connected:
            try:
                self.redis_client = redis.from_url(
                    settings.REDIS_URL,
                    encoding="utf-8",
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                )
                await self.redis_client.ping()
                self._connected = True
            except Exception:
                self.redis_client = None
                self._connected = False

    async def disconnect(self):
        if self.redis_client:
            await self.redis_client.close()
            self._connected = False

    async def get(self, key: str) -> Optional[Any]:
        if not self.redis_client:
            return None
        try:
            value = await self.redis_client.get(key)
            if value:
                return json.loads(value)
        except Exception:
            pass
        return None

    async def set(self, key: str, value: Any, ttl: int = 300) -> bool:
        if not self.redis_client:
            return False
        try:
            await self.redis_client.setex(key, ttl, json.dumps(value))
            return True
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        if not self.redis_client:
            return False
        try:
            await self.redis_client.delete(key)
            return True
        except Exception:
            return False

    async def delete_pattern(self, pattern: str) -> int:
        if not self.redis_client:
            return 0
        try:
            keys = []
            async for key in self.redis_client.scan_iter(match=pattern):
                keys.append(key)
            if keys:
                return await self.redis_client.delete(*keys)
        except Exception:
            pass
        return 0

    def generate_cache_key(self, prefix: str, **kwargs) -> str:
        sorted_params = sorted(kwargs.items())
        param_str = json.dumps(sorted_params, sort_keys=True)
        hash_suffix = hashlib.md5(param_str.encode()).hexdigest()[:8]
        return f"{prefix}:{hash_suffix}"


cache_service = CacheService()


async def get_cache() -> CacheService:
    await cache_service.connect()
    return cache_service


def cache_result(prefix: str, ttl: int = 300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache = await get_cache()
            
            cache_key = cache.generate_cache_key(prefix, args=str(args), **kwargs)
            
            cached = await cache.get(cache_key)
            if cached is not None:
                return cached
            
            result = await func(*args, **kwargs)
            
            await cache.set(cache_key, result, ttl)
            
            return result
        return wrapper
    return decorator
