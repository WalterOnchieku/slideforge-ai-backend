"""
Workspace model for SlideForge AI.

A Workspace is the tenant and collaboration boundary for shared
presentations, members, themes and other workspace-owned resources.
"""

from typing import TYPE_CHECKING
from uuid import UUID

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.export import Export
    from app.models.generation_job import GenerationJob
    from app.models.presentation import Presentation
    from app.models.research_source import ResearchSource
    from app.models.source_document import SourceDocument
    from app.models.theme import Theme
    from app.models.usage_event import UsageEvent
    from app.models.user import User
    from app.models.workspace_invitation import WorkspaceInvitation
    from app.models.workspace_member import WorkspaceMember


class Workspace(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Tenant boundary and collaborative working environment."""

    __tablename__ = "workspaces"

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    # Slugs are intended for workspace URLs and human-readable identifiers.
    # Application-level validation will enforce lowercase URL-safe values.
    slug: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )

    # RESTRICT protects historical creator attribution. A user account
    # cannot be physically deleted while it is referenced as a creator.
    created_by_user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        nullable=False,
        default=True,
        server_default="true",
    )

    creator: Mapped["User"] = relationship(
        "User",
        back_populates="created_workspaces",
        foreign_keys=[created_by_user_id],
    )

    members: Mapped[list["WorkspaceMember"]] = relationship(
        "WorkspaceMember",
        back_populates="workspace",
        foreign_keys="WorkspaceMember.workspace_id",
        passive_deletes="all",
    )

    invitations: Mapped[list["WorkspaceInvitation"]] = relationship(
        "WorkspaceInvitation",
        back_populates="workspace",
        foreign_keys="WorkspaceInvitation.workspace_id",
        passive_deletes="all",
    )

    themes: Mapped[list["Theme"]] = relationship(
        back_populates="workspace",
    )

    presentations: Mapped[list["Presentation"]] = relationship(
        back_populates="workspace",
        passive_deletes="all",
    )

    source_documents: Mapped[list["SourceDocument"]] = relationship(
        back_populates="workspace",
        passive_deletes="all",
    )

    research_sources: Mapped[list["ResearchSource"]] = relationship(
        back_populates="workspace",
        passive_deletes="all",
    )

    generation_jobs: Mapped[list["GenerationJob"]] = relationship(
        back_populates="workspace",
        passive_deletes="all",
    )

    exports: Mapped[list["Export"]] = relationship(
        back_populates="workspace",
        passive_deletes="all",
    )

    usage_events: Mapped[list["UsageEvent"]] = relationship(
        back_populates="workspace",
        passive_deletes="all",
    )

    __table_args__ = (
        Index(
            "ix_workspaces_created_by_user_id",
            "created_by_user_id",
        ),
    )

    def __repr__(self) -> str:
        """Return a concise workspace representation."""
        return f"Workspace(id={self.id!r}, slug={self.slug!r})"
