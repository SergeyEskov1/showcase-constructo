"""
Публичная витрина — то что видит конечный пользователь.
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src.showcase_constructor.api.dependencies import ShowcaseServiceDep

router = APIRouter(tags=["public"])
templates = Jinja2Templates(directory="src/showcase_constructor/templates")


@router.get("/s/{slug}", response_class=HTMLResponse)
async def showcase_page(
    slug: str,
    request: Request,
    service: ShowcaseServiceDep,
):
    """Публичная страница витрины."""
    showcase = await service.get_by_slug(slug)
    offers_data = await service.get_offers(showcase.widget_id)
    offers = offers_data.get("widgetInfo", {}).get("offers", [])

    return templates.TemplateResponse(
        "showcase.html",
        {
            "request": request,
            "showcase": showcase,
            "offers": offers,
        },
    )
