"""Asynchronous processing jobs initiated within a workspace."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.presentation import Presentation
    from app.models.presentation_version import PresentationVersion
    from app.models.usage_event import UsageEvent
    from app.models.user import User
    from app.models.workspace import Workspace


class GenerationJob(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Track durable execution state for asynchronous application work."""

    __tablename__ = "generation_jobs"

    __table_args__ = (
        CheckConstraint(
            "job_type IN ('PresentationGeneration', 'DocumentProcessing', 'Research')",
            name="job_type_valid",
        ),
        CheckConstraint(
            "status IN ('Queued', 'Running', 'Succeeded', 'Failed', 'Cancelled')",
            name="status_valid",
        ),
        CheckConstraint(
            "progress >= 0 AND progress <= 100",
            name="progress_range",
        ),
        UniqueConstraint(
            "celery_task_id",
            name="celery_task_id",
        ),
        ForeignKeyConstraint(
            ["presentation_id", "output_version_id"],
            [
                "presentation_versions.presentation_id",
                "presentation_versions.id",
            ],
            name="generation_job_presentation_version",
            ondelete="RESTRICT",
        ),
        Index("ix_generation_jobs_workspace_id", "workspace_id"),
        Index("ix_generation_jobs_presentation_id", "presentation_id"),
        Index("ix_generation_jobs_requested_by_user_id", "requested_by_user_id"),
        Index("ix_generation_jobs_status", "status"),
        Index("ix_generation_jobs_created_at", "created_at"),
    )

    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )

    presentation_id: Mapped[UUID] = mapped_column(
        ForeignKey("presentations.id", ondelete="RESTRICT"),
        nullable=False,
    )

    output_version_id: Mapped[UUID | None] = mapped_column(
        nullable=True,
    )

    requested_by_user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    job_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="Queued",
        server_default="Queued",
    )

    progress: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    celery_task_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    error_code: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    job_metadata: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    workspace: Mapped[Workspace] = relationship(
        back_populates="generation_jobs",
    )

    presentation: Mapped[Presentation] = relationship(
        back_populates="generation_jobs",
    )

    output_version: Mapped[PresentationVersion | None] = relationship(
        back_populates="generation_jobs",
        viewonly=True,
    )

    requested_by: Mapped[User] = relationship(
        back_populates="generation_jobs",
    )

    usage_events: Mapped[list[UsageEvent]] = relationship(
        back_populates="generation_job",
        passive_deletes="all",
    )

    def __repr__(self) -> str:
        """Return a concise representation of the job's identity and state."""
        return (
            f"<GenerationJob(id={self.id!r}, job_type={self.job_type!r}, "
            f"status={self.status!r})>"
        )
