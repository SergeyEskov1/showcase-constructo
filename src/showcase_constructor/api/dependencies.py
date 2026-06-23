"""
Dependency Injection провайдеры.
"""

from functools import cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.showcase_constructor.core.database import get_db
from src.showcase_constructor.core.cache import get_redis
from src.showcase_constructor.data.repositories.showcase_repo import ShowcaseRepository
from src.showcase_constructor.external.leads.client import LeadsApiClient
from src.showcase_constructor.services.showcase_service import ShowcaseService
from src.showcase_constructor.services.codex_service import CodexService


# Singletons
@cache
def get_leads_client() -> LeadsApiClient:
    return LeadsApiClient()


@cache
def get_codex_service() -> CodexService:
    return CodexService()


def reset_clients() -> None:
    get_leads_client.cache_clear()
    get_codex_service.cache_clear()


# Per-request
async def get_showcase_repo(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ShowcaseRepository:
    return ShowcaseRepository(db)


async def get_showcase_service(
    repo: Annotated[ShowcaseRepository, Depends(get_showcase_repo)],
) -> ShowcaseService:
    return ShowcaseService(
        repo=repo,
        offers_client=get_leads_client(),
        redis=get_redis(),
    )


# Type aliases
ShowcaseServiceDep = Annotated[ShowcaseService, Depends(get_showcase_service)]
CodexServiceDep = Annotated[CodexService, Depends(get_codex_service)]
