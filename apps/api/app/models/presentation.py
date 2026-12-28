"""Presentation model for workspace-owned slide decks."""

from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.presentation_version import PresentationVersion
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    and_,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.export import Export
    from app.models.generation_job import GenerationJob
    from app.models.theme import Theme
    from app.models.usage_event import UsageEvent
    from app.models.user import User
    from app.models.workspace import Workspace


class Presentation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A presentation owned by a workspace and created by a user.

    Presentation content is stored in versioned structured specifications.
    The current_version_id identifies the version currently selected for use.
    """

    __tablename__ = "presentations"

    __table_args__ = (
        CheckConstraint(
            "status IN ('Draft', 'Ready', 'Archived')",
            name="status",
        ),
        # The composite FK ensures that the selected current version belongs
        # to this same presentation, not merely to some other presentation.
        ForeignKeyConstraint(
            ["id", "current_version_id"],
            [
                "presentation_versions.presentation_id",
                "presentation_versions.id",
            ],
            name="fk_presentations_current_version_same_presentation",
            ondelete="RESTRICT",
            use_alter=True,
        ),
        Index("ix_presentations_workspace_id", "workspace_id"),
        Index("ix_presentations_created_by_user_id", "created_by_user_id"),
        Index("ix_presentations_theme_id", "theme_id"),
    )

    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )

    created_by_user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    theme_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("themes.id", ondelete="RESTRICT"),
        nullable=True,
    )

    current_version_id: Mapped[UUID | None] = mapped_column(
        nullable=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="Draft",
        server_default=text("'Draft'"),
    )

    workspace: Mapped[Workspace] = relationship(
        back_populates="presentations",
    )

    created_by: Mapped[User] = relationship(
        back_populates="created_presentations",
        foreign_keys=[created_by_user_id],
    )

    theme: Mapped[Theme | None] = relationship(
        back_populates="presentations",
    )

    versions: Mapped[list[PresentationVersion]] = relationship(
        back_populates="presentation",
        foreign_keys="PresentationVersion.presentation_id",
        passive_deletes="all",
    )

    current_version: Mapped[PresentationVersion | None] = relationship(
        primaryjoin=lambda: and_(
            Presentation.id == PresentationVersion.presentation_id,
            Presentation.current_version_id == PresentationVersion.id,
        ),
        foreign_keys=lambda: [
            Presentation.id,
            Presentation.current_version_id,
        ],
        viewonly=True,
        uselist=False,
    )

    generation_jobs: Mapped[list[GenerationJob]] = relationship(
        back_populates="presentation",
        passive_deletes="all",
    )

    exports: Mapped[list[Export]] = relationship(
        back_populates="presentation",
        passive_deletes="all",
    )

    usage_events: Mapped[list[UsageEvent]] = relationship(
        back_populates="presentation",
        passive_deletes="all",
    )

    def __repr__(self) -> str:
        """Return a concise representation of the presentation."""
        return (
            f"<Presentation(id={self.id!r}, title={self.title!r}, "
            f"status={self.status!r})>"
        )
