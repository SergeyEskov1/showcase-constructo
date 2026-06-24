"""
Конфигурация приложения.
"""

from functools import cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App
    app_name: str = "Showcase Constructor"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = False
    log_level: str = "INFO"

    # Database
    database_url: str

    # Redis
    redis_url: str = "redis://redis:6379/0"
    cache_ttl_seconds: int = 300

    # Leads API
    leads_api_base_url: str = "https://widgetmarket.ru"
    leads_api_timeout: float = 10.0

    # Codex
    codex_base_url: str = "https://devsin.leads.su/v1"
    codex_api_key: str
    codex_model: str = "codex-mini-latest"

    # Admin
    admin_username: str = "admin"
    admin_password: str

    # CORS — обязательно задать явно, дефолт намеренно отсутствует.
    # Пример для .env: CORS_ORIGINS='["http://localhost:8000"]'
    cors_origins: list[str]

    @field_validator("cors_origins")
    @classmethod
    def no_wildcard_in_production(cls, v: list[str], info) -> list[str]:
        if info.data.get("environment") == "production" and "*" in v:
            raise ValueError("cors_origins cannot contain '*' in production")
        return v

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
    )


@cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
