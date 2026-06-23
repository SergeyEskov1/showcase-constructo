"""
Redis клиент для кеширования офферов.
"""

from functools import cache as fn_cache

import redis.asyncio as aioredis

from .config import settings


@fn_cache
def get_redis() -> aioredis.Redis:
    return aioredis.from_url(settings.redis_url, decode_responses=True)


def reset_redis() -> None:
    get_redis.cache_clear()
