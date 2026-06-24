"""
Redis клиент для кеширования офферов.
Используем connection pool с retry_on_timeout вместо синглтона через @cache —
при рестарте Redis клиент восстановит соединение автоматически.
"""

import redis.asyncio as aioredis

from .config import settings

_redis_pool: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = aioredis.from_url(
            settings.redis_url,
            decode_responses=True,
            socket_connect_timeout=2,
            retry_on_timeout=True,
        )
    return _redis_pool


async def close_redis() -> None:
    global _redis_pool
    if _redis_pool is not None:
        await _redis_pool.aclose()
        _redis_pool = None
