"""
Dependency Injection провайдеры.
"""

from functools import cache
from typing import Annotated

import redis.asyncio as aioredis
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.showcase_constructor.core.database import get_db
from src.showcase_constructor.core.cache import get_redis
from src.showcase_constructor.data.repositories.showcase_repo import ShowcaseRepository
from src.showcase_constructor.external.leads.client import LeadsApiClient
from src.showcase_constructor.external.codex.client import CodexClient
from src.showcase_constructor.services.showcase_service import ShowcaseService


# Singletons
@cache
def get_leads_client() -> LeadsApiClient:
    return LeadsApiClient()


@cache
def get_codex_client() -> CodexClient:
    return CodexClient()


def reset_clients() -> None:
    get_leads_client.cache_clear()
    get_codex_client.cache_clear()


# Per-request
async def get_showcase_repo(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ShowcaseRepository:
    return ShowcaseRepository(db)


async def get_showcase_service(
    repo: Annotated[ShowcaseRepository, Depends(get_showcase_repo)],
    redis: Annotated[aioredis.Redis, Depends(get_redis)],
) -> ShowcaseService:
    return ShowcaseService(
        repo=repo,
        offers_client=get_leads_client(),
        redis=redis,
    )


# Type aliases
ShowcaseServiceDep = Annotated[ShowcaseService, Depends(get_showcase_service)]
CodexClientDep = Annotated[CodexClient, Depends(get_codex_client)]
