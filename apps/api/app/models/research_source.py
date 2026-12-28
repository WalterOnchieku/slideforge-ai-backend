"""External research sources used as presentation evidence."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.slide_citation import SlideCitation
    from app.models.user import User
    from app.models.workspace import Workspace


class ResearchSource(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """An external resource discovered during presentation research.

    Sources are scoped to a workspace. Canonical URL normalization and
    deduplication are handled by the application research service.
    """

    __tablename__ = "research_sources"

    __table_args__ = (
        CheckConstraint(
            "source_type IN ('Web', 'Academic', 'News', 'Report', 'Other')",
            name="source_type",
        ),
        CheckConstraint(
            "retrieval_status IN ('Pending', 'Retrieved', 'Failed')",
            name="retrieval_status",
        ),
        CheckConstraint(
            "length(content_hash) = 64 OR content_hash IS NULL",
            name="content_hash_length",
        ),
        CheckConstraint(
            "jsonb_typeof(source_metadata) = 'object'",
            name="source_metadata_object",
        ),
        UniqueConstraint(
            "workspace_id",
            "canonical_url",
            name="workspace_canonical_url",
        ),
        Index("ix_research_sources_workspace_id", "workspace_id"),
        Index("ix_research_sources_discovered_by_user_id", "discovered_by_user_id"),
        Index("ix_research_sources_domain", "domain"),
        Index("ix_research_sources_source_type", "source_type"),
    )

    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )

    discovered_by_user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    url: Mapped[str] = mapped_column(
        String(2048),
        nullable=False,
    )

    canonical_url: Mapped[str] = mapped_column(
        String(2048),
        nullable=False,
    )

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    source_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="Web",
        server_default=text("'Web'"),
    )

    publisher: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    author: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    domain: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    published_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    accessed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )

    content_excerpt: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    content_hash: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    retrieval_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="Pending",
        server_default=text("'Pending'"),
    )

    source_metadata: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    workspace: Mapped[Workspace] = relationship(
        back_populates="research_sources",
    )

    discovered_by: Mapped[User | None] = relationship(
        back_populates="discovered_research_sources",
        foreign_keys=[discovered_by_user_id],
    )

    citations: Mapped[list[SlideCitation]] = relationship(
        back_populates="research_source",
        passive_deletes="all",
    )

    def __repr__(self) -> str:
        """Return a concise representation without dumping source metadata."""
        return (
            f"<ResearchSource(id={self.id!r}, title={self.title!r}, "
            f"source_type={self.source_type!r})>"
        )
