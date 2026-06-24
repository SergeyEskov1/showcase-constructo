"""
Showcase Constructor — точка входа.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.showcase_constructor.core.config import settings
from src.showcase_constructor.core.database import init_db, dispose_engine
from src.showcase_constructor.core.cache import close_redis
from src.showcase_constructor.core.exceptions import register_exception_handlers
from src.showcase_constructor.api.dependencies import get_leads_client, get_codex_client, reset_clients
from src.showcase_constructor.api.v1.routers import admin, public, health

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=settings.log_level)
    await init_db()
    logger.info("Application started [env=%s]", settings.environment)
    yield
    client = get_leads_client()
    await client.close()
    codex = get_codex_client()
    await codex.close()
    reset_clients()
    await close_redis()
    await dispose_engine()
    logger.info("Application stopped")


app = FastAPI(
    title="Showcase Constructor",
    description="MVP конструктора витрин финансовых офферов",
    version="0.2.0",
    lifespan=lifespan,
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(public.router)
app.include_router(admin.router)
app.include_router(health.router)


@app.get("/")
async def root():
    return {"message": "Showcase Constructor API", "docs": "/docs", "admin": "/admin/"}
