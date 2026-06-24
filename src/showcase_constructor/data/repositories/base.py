"""
Базовый репозиторий с Generic CRUD.
"""

from datetime import datetime, timezone
from typing import Generic, Type, TypeVar
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

T = TypeVar("T")


class BaseRepository(Generic[T]):
    def __init__(self, session: AsyncSession, model: Type[T]):
        self.session = session
        self.model = model

    async def create(self, data: BaseModel) -> T:
        # exclude_unset=True — не передаём поля которые не были явно заданы,
        # SQLAlchemy применит дефолты из модели
        instance = self.model(**data.model_dump(exclude_unset=True))
        self.session.add(instance)
        await self.session.commit()
        await self.session.refresh(instance)
        return instance

    async def get_by_id(self, id: UUID) -> T | None:
        return await self.session.get(self.model, id)

    async def update(self, id: UUID, data: BaseModel) -> T | None:
        instance = await self.get_by_id(id)
        if instance is None:
            return None
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(instance, key, value)
        # onupdate через lambda не работает в async SQLAlchemy при setattr+commit
        if hasattr(instance, "updated_at"):
            instance.updated_at = datetime.now(timezone.utc)
        await self.session.commit()
        await self.session.refresh(instance)
        return instance

    async def delete(self, id: UUID) -> bool:
        instance = await self.get_by_id(id)
        if instance is None:
            return False
        await self.session.delete(instance)
        await self.session.commit()
        return True

    async def get_all(self, limit: int = 100, offset: int = 0) -> list[T]:
        result = await self.session.execute(
            select(self.model).limit(limit).offset(offset)
        )
        return list(result.scalars().all())
