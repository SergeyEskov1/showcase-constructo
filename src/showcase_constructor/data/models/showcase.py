"""
ORM модель витрины.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.showcase_constructor.core.base import Base


class Showcase(Base):
    __tablename__ = "showcases"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    widget_id: Mapped[int] = mapped_column(Integer, nullable=False)

    banner_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    color_scheme: Mapped[str] = mapped_column(String(50), default="green", nullable=False)
    button_text: Mapped[str] = mapped_column(String(100), default="Получить деньги", nullable=False)
    text_title: Mapped[str | None] = mapped_column(String(500), nullable=True)
    text_subtitle: Mapped[str | None] = mapped_column(String(500), nullable=True)
    custom_code: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    # onupdate через lambda не работает при setattr+commit в async SQLAlchemy.
    # updated_at обновляется явно в BaseRepository.update.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<Showcase(slug={self.slug}, widget_id={self.widget_id})>"
