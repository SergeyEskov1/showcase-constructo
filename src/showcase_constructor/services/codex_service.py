"""
Сервис генерации текста через OpenAI Codex (leads proxy).
"""

import logging
from openai import AsyncOpenAI

from src.showcase_constructor.core.config import settings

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


class CodexService:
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
            import json
            text = response.output_text.strip()
            return json.loads(text)
        except Exception as e:
            logger.warning("Codex generation failed: %s", e)
            return {"title": "", "subtitle": ""}

    async def close(self) -> None:
        await self._client.close()
