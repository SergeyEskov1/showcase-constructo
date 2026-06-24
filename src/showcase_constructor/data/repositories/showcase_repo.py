"""
Репозиторий витрин.
"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.showcase_constructor.data.models.showcase import Showcase
from .base import BaseRepository


class ShowcaseRepository(BaseRepository[Showcase]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Showcase)

    async def get_by_slug(self, slug: str) -> Showcase | None:
        result = await self.session.execute(
            select(Showcase).where(
                Showcase.slug == slug,
                Showcase.is_active.is_(True),
            )
        )
        return result.scalar_one_or_none()

    async def slug_exists(self, slug: str) -> bool:
        result = await self.session.execute(
            select(Showcase.id).where(Showcase.slug == slug)
        )
        return result.scalar_one_or_none() is not None
