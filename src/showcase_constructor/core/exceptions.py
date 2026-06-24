"""
Маппинг доменных исключений на HTTP-ответы.
Доменный слой не знает про HTTP — только этот файл.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.showcase_constructor.domain.exceptions import (
    ShowcaseNotFoundException,
    ShowcaseSlugTakenException,
    OffersUnavailableException,
    CodexUnavailableException,
    CodexParseException,
)


def register_exception_handlers(app: FastAPI) -> None:

    @app.exception_handler(ShowcaseNotFoundException)
    async def handle_not_found(request: Request, exc: ShowcaseNotFoundException):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(ShowcaseSlugTakenException)
    async def handle_slug_taken(request: Request, exc: ShowcaseSlugTakenException):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(OffersUnavailableException)
    async def handle_offers_unavailable(request: Request, exc: OffersUnavailableException):
        return JSONResponse(status_code=503, content={"detail": "Offers service unavailable"})

    @app.exception_handler(CodexUnavailableException)
    async def handle_codex_unavailable(request: Request, exc: CodexUnavailableException):
        return JSONResponse(status_code=503, content={"detail": "AI service unavailable"})

    @app.exception_handler(CodexParseException)
    async def handle_codex_parse(request: Request, exc: CodexParseException):
        return JSONResponse(status_code=502, content={"detail": str(exc)})
