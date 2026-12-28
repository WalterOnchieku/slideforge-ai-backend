"""Slide model for versioned presentation content."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from app.db.base import Base, UUIDPrimaryKeyMixin
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.presentation_version import PresentationVersion
    from app.models.slide_citation import SlideCitation


class Slide(UUIDPrimaryKeyMixin, Base):
    """A structured slide belonging to a specific presentation version.

    Slides are version-scoped snapshots. A slide in one version is independent
    of slides with the same position in another version.
    """

    __tablename__ = "slides"

    __table_args__ = (
        CheckConstraint(
            "position > 0",
            name="position_positive",
        ),
        CheckConstraint(
            "jsonb_typeof(content) = 'object'",
            name="content_object",
        ),
        UniqueConstraint(
            "presentation_version_id",
            "position",
            name="version_slide_position",
        ),
    )

    presentation_version_id: Mapped[UUID] = mapped_column(
        ForeignKey("presentation_versions.id", ondelete="RESTRICT"),
        nullable=False,
    )

    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    title: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    layout: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    content: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    speaker_notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )

    presentation_version: Mapped[PresentationVersion] = relationship(
        back_populates="slides",
    )

    citations: Mapped[list[SlideCitation]] = relationship(
        back_populates="slide",
        order_by="SlideCitation.position",
        passive_deletes="all",
    )

    def __repr__(self) -> str:
        """Return a concise representation without dumping slide content."""
        return (
            f"<Slide(id={self.id!r}, "
            f"presentation_version_id={self.presentation_version_id!r}, "
            f"position={self.position})>"
        )
