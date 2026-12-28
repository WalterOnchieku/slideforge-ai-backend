"""Uploaded source documents used as presentation evidence."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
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
    from app.models.slide_citation import SlideCitation
    from app.models.user import User
    from app.models.workspace import Workspace


class SourceDocument(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Metadata and storage reference for a workspace-uploaded document.

    The original file and any extracted text are stored outside PostgreSQL.
    This model tracks their storage location and processing lifecycle.
    """

    __tablename__ = "source_documents"

    __table_args__ = (
        CheckConstraint(
            "file_size_bytes > 0",
            name="file_size_positive",
        ),
        CheckConstraint(
            "page_count IS NULL OR page_count > 0",
            name="page_count_positive",
        ),
        CheckConstraint(
            "processing_status IN "
            "('Uploaded', 'Processing', 'Processed', 'Failed', 'Archived')",
            name="processing_status",
        ),
        CheckConstraint(
            "length(checksum_sha256) = 64",
            name="checksum_sha256_length",
        ),
        CheckConstraint(
            "jsonb_typeof(document_metadata) = 'object'",
            name="document_metadata_object",
        ),
        UniqueConstraint(
            "storage_provider",
            "storage_key",
            name="source_document_storage_location",
        ),
        Index("ix_source_documents_workspace_id", "workspace_id"),
        Index("ix_source_documents_uploaded_by_user_id", "uploaded_by_user_id"),
        Index("ix_source_documents_processing_status", "processing_status"),
    )

    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )

    uploaded_by_user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    original_filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    storage_provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    storage_key: Mapped[str] = mapped_column(
        String(1024),
        nullable=False,
    )

    mime_type: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    file_size_bytes: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    checksum_sha256: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    processing_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="Uploaded",
        server_default=text("'Uploaded'"),
    )

    page_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    processing_error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    document_metadata: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    processed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    workspace: Mapped[Workspace] = relationship(
        back_populates="source_documents",
    )

    uploaded_by: Mapped[User] = relationship(
        back_populates="uploaded_source_documents",
        foreign_keys=[uploaded_by_user_id],
    )

    citations: Mapped[list[SlideCitation]] = relationship(
        back_populates="source_document",
        passive_deletes="all",
    )

    def __repr__(self) -> str:
        """Return a concise representation without exposing storage details."""
        return (
            f"<SourceDocument(id={self.id!r}, "
            f"filename={self.original_filename!r}, "
            f"processing_status={self.processing_status!r})>"
        )
