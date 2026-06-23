"""
Конструктор витрин (админка партнёра).
"""

from uuid import UUID

from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from src.showcase_constructor.api.dependencies import ShowcaseServiceDep, CodexServiceDep
from src.showcase_constructor.api.v1.schemas.showcase import (
    ShowcaseCreate, ShowcaseUpdate, ShowcaseResponse,
    GenerateTextsRequest, GenerateTextsResponse,
)

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="src/showcase_constructor/templates")


# ── HTML страницы конструктора ──────────────────────────────────────────────

@router.get("/", response_class=HTMLResponse)
async def admin_index(request: Request, service: ShowcaseServiceDep):
    """Список витрин."""
    showcases = await service.get_all()
    return templates.TemplateResponse(
        "admin/index.html",
        {"request": request, "showcases": showcases},
    )


@router.get("/create", response_class=HTMLResponse)
async def admin_create_page(request: Request):
    """Форма создания витрины."""
    return templates.TemplateResponse(
        "admin/editor.html",
        {"request": request, "showcase": None},
    )


@router.get("/edit/{id}", response_class=HTMLResponse)
async def admin_edit_page(id: UUID, request: Request, service: ShowcaseServiceDep):
    """Форма редактирования витрины."""
    showcase = await service.get_by_slug(str(id))
    return templates.TemplateResponse(
        "admin/editor.html",
        {"request": request, "showcase": showcase},
    )


# ── REST API конструктора ───────────────────────────────────────────────────

@router.get("/api/showcases", response_model=list[ShowcaseResponse])
async def list_showcases(service: ShowcaseServiceDep):
    return await service.get_all()


@router.post("/api/showcases", response_model=ShowcaseResponse, status_code=201)
async def create_showcase(data: ShowcaseCreate, service: ShowcaseServiceDep):
    return await service.create(data)


@router.put("/api/showcases/{id}", response_model=ShowcaseResponse)
async def update_showcase(id: UUID, data: ShowcaseUpdate, service: ShowcaseServiceDep):
    return await service.update(id, data)


@router.delete("/api/showcases/{id}", status_code=204)
async def delete_showcase(id: UUID, service: ShowcaseServiceDep):
    await service.delete(id)


# ── Codex: генерация текста ─────────────────────────────────────────────────

@router.post("/api/generate-texts", response_model=GenerateTextsResponse)
async def generate_texts(
    data: GenerateTextsRequest,
    codex: CodexServiceDep,
):
    """Сгенерировать заголовок и подзаголовок через Codex AI."""
    result = await codex.generate_texts(data.description)
    return GenerateTextsResponse(
        title=result.get("title", ""),
        subtitle=result.get("subtitle", ""),
    )
