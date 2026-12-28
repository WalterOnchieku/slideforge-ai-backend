"""Theme model for platform-wide and workspace-specific presentation themes."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from uuid import UUID

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.presentation import Presentation
    from app.models.workspace import Workspace


class Theme(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A reusable visual configuration for presentations.

    A NULL workspace_id identifies a platform-wide built-in theme.
    A non-NULL workspace_id identifies a theme owned by that workspace.
    """

    __tablename__ = "themes"

    __table_args__ = (
        CheckConstraint(
            "jsonb_typeof(config) = 'object'",
            name="config_object",
        ),
        Index(
            "uq_themes_global_slug",
            "slug",
            unique=True,
            postgresql_where=text("workspace_id IS NULL"),
        ),
        Index(
            "uq_themes_workspace_slug",
            "workspace_id",
            "slug",
            unique=True,
            postgresql_where=text("workspace_id IS NOT NULL"),
        ),
    )

    workspace_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=True,
    )

    name: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    config: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("true"),
    )

    workspace: Mapped[Workspace | None] = relationship(
        back_populates="themes",
    )

    presentations: Mapped[list[Presentation]] = relationship(
        back_populates="theme",
        passive_deletes="all",
    )

    def __repr__(self) -> str:
        """Return a concise representation without dumping JSON configuration."""
        return (
            f"<Theme(id={self.id!r}, name={self.name!r}, "
            f"workspace_id={self.workspace_id!r})>"
        )
