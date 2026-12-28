"""Evidence citations attached to individual presentation slides."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import UUID

from app.db.base import Base, UUIDPrimaryKeyMixin
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.research_source import ResearchSource
    from app.models.slide import Slide
    from app.models.source_document import SourceDocument


class SlideCitation(UUIDPrimaryKeyMixin, Base):
    """A reference connecting a slide to exactly one evidence source.

    Evidence can originate from a workspace-uploaded document or an external
    research source. Citation ordering is scoped to the individual slide.
    """

    __tablename__ = "slide_citations"

    __table_args__ = (
        CheckConstraint(
            """
            (
                source_document_id IS NOT NULL
                AND research_source_id IS NULL
            )
            OR
            (
                source_document_id IS NULL
                AND research_source_id IS NOT NULL
            )
            """,
            name="exactly_one_evidence_source",
        ),
        CheckConstraint(
            "position > 0",
            name="position_positive",
        ),
        UniqueConstraint(
            "slide_id",
            "position",
            name="slide_citation_position",
        ),
        Index(
            "ix_slide_citations_source_document_id",
            "source_document_id",
        ),
        Index(
            "ix_slide_citations_research_source_id",
            "research_source_id",
        ),
    )

    slide_id: Mapped[UUID] = mapped_column(
        ForeignKey("slides.id", ondelete="RESTRICT"),
        nullable=False,
    )

    source_document_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("source_documents.id", ondelete="RESTRICT"),
        nullable=True,
    )

    research_source_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("research_sources.id", ondelete="RESTRICT"),
        nullable=True,
    )

    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    label: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    evidence_excerpt: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    locator: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )

    slide: Mapped[Slide] = relationship(
        back_populates="citations",
    )

    source_document: Mapped[SourceDocument | None] = relationship(
        back_populates="citations",
    )

    research_source: Mapped[ResearchSource | None] = relationship(
        back_populates="citations",
    )

    def __repr__(self) -> str:
        """Return a concise representation without exposing evidence text."""
        return (
            f"<SlideCitation(id={self.id!r}, slide_id={self.slide_id!r}, "
            f"position={self.position})>"
        )
