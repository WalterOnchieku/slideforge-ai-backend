"""Export records for generated presentation artifacts."""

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
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.presentation import Presentation
    from app.models.presentation_version import PresentationVersion
    from app.models.usage_event import UsageEvent
    from app.models.user import User
    from app.models.workspace import Workspace


class Export(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Track an exported artifact and the presentation snapshot it represents."""

    __tablename__ = "exports"

    __table_args__ = (
        CheckConstraint(
            "export_format IN ('PPTX', 'PDF')",
            name="export_format_valid",
        ),
        CheckConstraint(
            "status IN ('Queued', 'Processing', 'Succeeded', 'Failed')",
            name="status_valid",
        ),
        CheckConstraint(
            "file_size_bytes IS NULL OR file_size_bytes > 0",
            name="file_size_positive",
        ),
        CheckConstraint(
            "checksum_sha256 IS NULL OR length(checksum_sha256) = 64",
            name="checksum_sha256_length",
        ),
        CheckConstraint(
            "(storage_provider IS NULL AND storage_key IS NULL) "
            "OR (storage_provider IS NOT NULL AND storage_key IS NOT NULL)",
            name="storage_location_pair",
        ),
        UniqueConstraint(
            "storage_provider",
            "storage_key",
            name="export_storage_location",
        ),
        ForeignKeyConstraint(
            ["presentation_id", "presentation_version_id"],
            [
                "presentation_versions.presentation_id",
                "presentation_versions.id",
            ],
            name="export_presentation_version",
            ondelete="RESTRICT",
        ),
        Index("ix_exports_workspace_id", "workspace_id"),
        Index("ix_exports_presentation_id", "presentation_id"),
        Index("ix_exports_presentation_version_id", "presentation_version_id"),
        Index("ix_exports_requested_by_user_id", "requested_by_user_id"),
        Index("ix_exports_status", "status"),
        Index("ix_exports_created_at", "created_at"),
    )

    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )

    presentation_id: Mapped[UUID] = mapped_column(
        ForeignKey("presentations.id", ondelete="RESTRICT"),
        nullable=False,
    )

    presentation_version_id: Mapped[UUID] = mapped_column(
        nullable=False,
    )

    requested_by_user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    export_format: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="Queued",
        server_default="Queued",
    )

    storage_provider: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    storage_key: Mapped[str | None] = mapped_column(
        String(1024),
        nullable=True,
    )

    filename: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    mime_type: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    file_size_bytes: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    checksum_sha256: Mapped[str | None] = mapped_column(
        String(64),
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

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    workspace: Mapped[Workspace] = relationship(
        back_populates="exports",
    )

    presentation: Mapped[Presentation] = relationship(
        back_populates="exports",
    )

    presentation_version: Mapped[PresentationVersion] = relationship(
        back_populates="exports",
        viewonly=True,
    )

    requested_by: Mapped[User] = relationship(
        back_populates="exports",
    )

    usage_events: Mapped[list[UsageEvent]] = relationship(
        back_populates="export",
        passive_deletes="all",
    )

    def __repr__(self) -> str:
        """Return a concise representation without exposing storage details."""
        return (
            f"<Export(id={self.id!r}, export_format={self.export_format!r}, "
            f"status={self.status!r})>"
        )
