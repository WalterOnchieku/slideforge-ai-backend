"""Immutable structured snapshots of presentations."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from app.db.base import Base, UUIDPrimaryKeyMixin
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.export import Export
    from app.models.generation_job import GenerationJob
    from app.models.presentation import Presentation
    from app.models.slide import Slide
    from app.models.user import User


class PresentationVersion(UUIDPrimaryKeyMixin, Base):
    """An immutable snapshot of a presentation's structured specification.

    A version belongs to exactly one presentation. Its version number is
    unique within that presentation.
    """

    __tablename__ = "presentation_versions"

    __table_args__ = (
        CheckConstraint(
            "version_number > 0",
            name="version_number_positive",
        ),
        CheckConstraint(
            "schema_version > 0",
            name="schema_version_positive",
        ),
        CheckConstraint(
            "jsonb_typeof(specification) = 'object'",
            name="specification_object",
        ),
        UniqueConstraint(
            "presentation_id",
            "version_number",
            name="presentation_version_number",
        ),
        # Required as the referenced key for Presentation's composite
        # current-version foreign key.
        UniqueConstraint(
            "presentation_id",
            "id",
            name="presentation_version_identity",
        ),
        Index(
            "ix_presentation_versions_created_by_user_id",
            "created_by_user_id",
        ),
    )

    presentation_id: Mapped[UUID] = mapped_column(
        ForeignKey("presentations.id", ondelete="RESTRICT"),
        nullable=False,
    )

    version_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    schema_version: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default=text("1"),
    )

    specification: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    change_summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_by_user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )

    presentation: Mapped[Presentation] = relationship(
        back_populates="versions",
        foreign_keys=[presentation_id],
    )

    created_by: Mapped[User | None] = relationship(
        back_populates="created_versions",
        foreign_keys=[created_by_user_id],
    )

    slides: Mapped[list[Slide]] = relationship(
        back_populates="presentation_version",
        order_by="Slide.position",
        passive_deletes="all",
    )

    generation_jobs: Mapped[list[GenerationJob]] = relationship(
        back_populates="output_version",
        viewonly=True,
    )

    exports: Mapped[list[Export]] = relationship(
        back_populates="presentation_version",
        viewonly=True,
    )

    def __repr__(self) -> str:
        """Return a concise representation without dumping the specification."""
        return (
            f"<PresentationVersion(id={self.id!r}, "
            f"presentation_id={self.presentation_id!r}, "
            f"version_number={self.version_number})>"
        )
