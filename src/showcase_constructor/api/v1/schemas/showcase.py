"""
Pydantic схемы для витрин.
"""

import re
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


def _validate_slug(v: str) -> str:
    if not re.match(r'^[a-z0-9-]+$', v):
        raise ValueError("Slug must contain only lowercase letters, digits and hyphens")
    return v


class ShowcaseCreate(BaseModel):
    slug: str = Field(..., min_length=3, max_length=100)
    title: str = Field(..., min_length=1, max_length=500)
    description: str | None = None
    widget_id: int = Field(..., gt=0)
    banner_url: str | None = None
    color_scheme: str = "green"
    button_text: str = "Получить деньги"
    text_title: str | None = None
    text_subtitle: str | None = None
    custom_code: str | None = None

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        return _validate_slug(v)


class ShowcaseUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=500)
    description: str | None = None
    banner_url: str | None = None
    color_scheme: str | None = None
    button_text: str | None = None
    text_title: str | None = None
    text_subtitle: str | None = None
    custom_code: str | None = None
    is_active: bool | None = None


class ShowcaseResponse(BaseModel):
    id: UUID
    slug: str
    title: str
    description: str | None
    widget_id: int
    banner_url: str | None
    color_scheme: str
    button_text: str
    text_title: str | None
    text_subtitle: str | None
    custom_code: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class GenerateTextsRequest(BaseModel):
    description: str = Field(..., min_length=10, max_length=500)


class GenerateTextsResponse(BaseModel):
    title: str
    subtitle: str
