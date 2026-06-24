"""
Доменные исключения — без HTTP-кодов.
Маппинг на HTTP происходит в core/exceptions.py.
"""


class ShowcaseNotFoundException(Exception):
    def __init__(self, identifier: str):
        self.identifier = identifier
        super().__init__(f"Showcase '{identifier}' not found")


class ShowcaseSlugTakenException(Exception):
    def __init__(self, slug: str):
        self.slug = slug
        super().__init__(f"Slug '{slug}' is already taken")


class OffersUnavailableException(Exception):
    pass


class CodexUnavailableException(Exception):
    pass


class CodexParseException(Exception):
    pass
