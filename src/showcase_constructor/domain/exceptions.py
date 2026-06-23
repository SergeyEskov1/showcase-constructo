"""
Доменные исключения.
"""

from src.showcase_constructor.core.exceptions import AppException


class ShowcaseNotFoundException(AppException):
    def __init__(self, slug: str):
        super().__init__(f"Showcase '{slug}' not found", status_code=404)


class ShowcaseSlugTakenException(AppException):
    def __init__(self, slug: str):
        super().__init__(f"Slug '{slug}' is already taken", status_code=409)


class OffersUnavailableException(AppException):
    def __init__(self):
        super().__init__("Offers service is unavailable", status_code=503)
