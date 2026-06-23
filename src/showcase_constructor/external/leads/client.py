"""
Клиент для Leads/WidgetMarket API.
"""

import httpx

from src.showcase_constructor.core.config import settings
from src.showcase_constructor.domain.ports.offers_port import OffersPort
from src.showcase_constructor.domain.exceptions import OffersUnavailableException


class LeadsApiClient(OffersPort):
    """HTTP клиент к widgetmarket.ru API."""

    def __init__(self):
        self._client = httpx.AsyncClient(
            base_url=settings.leads_api_base_url,
            timeout=settings.leads_api_timeout,
        )

    async def get_offers(self, widget_id: int) -> dict:
        """Получить данные витрины по widget_id."""
        try:
            response = await self._client.get("/", params={"id": widget_id})
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException:
            raise OffersUnavailableException()
        except httpx.HTTPError:
            raise OffersUnavailableException()

    async def close(self) -> None:
        await self._client.aclose()
