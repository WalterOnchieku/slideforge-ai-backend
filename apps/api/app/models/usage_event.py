"""Append-only records of workspace resource consumption."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import TYPE_CHECKING
from uuid import UUID

from app.db.base import Base, UUIDPrimaryKeyMixin
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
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
    from app.models.user import User
    from app.models.workspace import Workspace


class UsageEvent(UUIDPrimaryKeyMixin, Base):
    """Record a measurable resource-consumption event."""

    __tablename__ = "usage_events"

    __table_args__ = (
        CheckConstraint(
            "event_type IN "
            "('AI_GENERATION', 'RESEARCH', 'DOCUMENT_PROCESSING', 'EXPORT')",
            name="event_type_valid",
        ),
        CheckConstraint(
            "quantity > 0",
            name="quantity_positive",
        ),
        UniqueConstraint(
            "workspace_id",
            "idempotency_key",
            name="workspace_idempotency_key",
        ),
        Index("ix_usage_events_workspace_created_at", "workspace_id", "created_at"),
        Index("ix_usage_events_user_id", "user_id"),
        Index("ix_usage_events_presentation_id", "presentation_id"),
        Index("ix_usage_events_generation_job_id", "generation_job_id"),
        Index("ix_usage_events_export_id", "export_id"),
        Index("ix_usage_events_event_type", "event_type"),
    )

    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    presentation_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("presentations.id", ondelete="RESTRICT"),
        nullable=True,
    )

    generation_job_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("generation_jobs.id", ondelete="RESTRICT"),
        nullable=True,
    )

    export_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("exports.id", ondelete="RESTRICT"),
        nullable=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    quantity: Mapped[Decimal] = mapped_column(
        Numeric(20, 6),
        nullable=False,
    )

    unit: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    provider: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    model_identifier: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    idempotency_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    event_metadata: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )

    workspace: Mapped[Workspace] = relationship(
        back_populates="usage_events",
    )

    user: Mapped[User] = relationship(
        back_populates="usage_events",
    )

    presentation: Mapped[Presentation | None] = relationship(
        back_populates="usage_events",
    )

    generation_job: Mapped[GenerationJob | None] = relationship(
        back_populates="usage_events",
    )

    export: Mapped[Export | None] = relationship(
        back_populates="usage_events",
    )

    def __repr__(self) -> str:
        """Return a concise representation of the recorded usage."""
        return (
            f"<UsageEvent(id={self.id!r}, event_type={self.event_type!r}, "
            f"quantity={self.quantity!r}, unit={self.unit!r})>"
        )
