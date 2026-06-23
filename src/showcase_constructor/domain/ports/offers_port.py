"""
Порт для получения офферов (абстракция над leads API).
"""

from abc import ABC, abstractmethod


class OffersPort(ABC):
    @abstractmethod
    async def get_offers(self, widget_id: int) -> dict:
        """Получить данные витрины по widget_id."""
        ...
