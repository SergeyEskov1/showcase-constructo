"""
Сервис для работы с витринами.
"""

import json
import logging
from uuid import UUID

import redis.asyncio as aioredis

from src.showcase_constructor.core.config import settings
from src.showcase_constructor.data.repositories.showcase_repo import ShowcaseRepository
from src.showcase_constructor.data.models.showcase import Showcase
from src.showcase_constructor.domain.exceptions import (
    ShowcaseNotFoundException,
    ShowcaseSlugTakenException,
)
from src.showcase_constructor.domain.ports.offers_port import OffersPort

logger = logging.getLogger(__name__)

OFFERS_CACHE_KEY = "offers:{widget_id}"


class ShowcaseService:
    def __init__(
        self,
        repo: ShowcaseRepository,
        offers_client: OffersPort,
        redis: aioredis.Redis,
    ):
        self.repo = repo
        self.offers_client = offers_client
        self.redis = redis

    async def get_by_slug(self, slug: str) -> Showcase:
        showcase = await self.repo.get_by_slug(slug)
        if showcase is None:
            raise ShowcaseNotFoundException(slug)
        return showcase

    async def get_by_id(self, id: UUID) -> Showcase:
        showcase = await self.repo.get_by_id(id)
        if showcase is None:
            raise ShowcaseNotFoundException(str(id))
        return showcase

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[Showcase]:
        return await self.repo.get_all(limit=limit, offset=offset)

    async def create(self, data) -> Showcase:
        if await self.repo.slug_exists(data.slug):
            raise ShowcaseSlugTakenException(data.slug)
        return await self.repo.create(data)

    async def update(self, id: UUID, data) -> Showcase:
        showcase = await self.repo.update(id, data)
        if showcase is None:
            raise ShowcaseNotFoundException(str(id))
        return showcase

    async def delete(self, id: UUID) -> None:
        deleted = await self.repo.delete(id)
        if not deleted:
            raise ShowcaseNotFoundException(str(id))

    async def get_offers(self, widget_id: int) -> dict:
        """Получить офферы с кешированием в Redis.
        
        Redis недоступность не блокирует страницу — идём напрямую к leads API.
        """
        cache_key = OFFERS_CACHE_KEY.format(widget_id=widget_id)

        try:
            cached = await self.redis.get(cache_key)
            if cached:
                logger.debug("Offers cache hit for widget_id=%s", widget_id)
                return json.loads(cached)
        except Exception:
            logger.warning("Redis unavailable, fetching offers without cache")

        data = await self.offers_client.get_offers(widget_id)

        try:
            await self.redis.set(cache_key, json.dumps(data), ex=settings.cache_ttl_seconds)
        except Exception:
            logger.warning("Failed to cache offers for widget_id=%s", widget_id)

        return data
