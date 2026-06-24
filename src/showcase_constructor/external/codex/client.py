"""
Клиент для OpenAI Codex через leads proxy.
Перемещён из services/ в external/ — это внешний сервис, не бизнес-логика.
"""

import json
import logging

from openai import AsyncOpenAI, APIConnectionError, AuthenticationError, RateLimitError

from src.showcase_constructor.core.config import settings
from src.showcase_constructor.domain.exceptions import (
    CodexUnavailableException,
    CodexParseException,
)

logger = logging.getLogger(__name__)

PROMPT_TEMPLATE = """Ты помощник для создания витрин финансовых офферов (МФО/займы).
Партнёр описывает свою аудиторию: {description}

Сгенерируй привлекательный заголовок и подзаголовок для витрины финансовых офферов.
Ответь строго в формате JSON:
{{"title": "...", "subtitle": "..."}}

Требования:
- Заголовок: до 60 символов, цепляющий, без кликбейта
- Подзаголовок: до 120 символов, объясняет выгоду
- Тон: доверительный, профессиональный
"""


class CodexClient:
    def __init__(self):
        self._client = AsyncOpenAI(
            api_key=settings.codex_api_key,
            base_url=settings.codex_base_url,
        )

    async def generate_texts(self, description: str) -> dict[str, str]:
        """Сгенерировать заголовок и подзаголовок витрины."""
        try:
            response = await self._client.responses.create(
                model=settings.codex_model,
                input=PROMPT_TEMPLATE.format(description=description),
            )
            text = response.output_text.strip()
        except AuthenticationError:
            logger.critical("Codex API key invalid — check CODEX_API_KEY env var")
            raise
        except (APIConnectionError, RateLimitError) as e:
            logger.error("Codex API unavailable: %s", e)
            raise CodexUnavailableException() from e

        try:
            return json.loads(text)
        except json.JSONDecodeError:
            logger.error("Codex returned non-JSON: %.200s", text)
            raise CodexParseException("Unexpected response format from Codex")

    async def close(self) -> None:
        await self._client.close()
