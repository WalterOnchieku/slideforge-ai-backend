"""
User model for SlideForge AI.

A User represents a global account identity. Users are independent
of workspaces and can participate in multiple workspaces through
the WorkspaceMember association model.
"""

from datetime import datetime
from typing import TYPE_CHECKING

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import Boolean, DateTime, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.export import Export
    from app.models.generation_job import GenerationJob
    from app.models.presentation import Presentation
    from app.models.presentation_version import PresentationVersion
    from app.models.research_source import ResearchSource
    from app.models.source_document import SourceDocument
    from app.models.usage_event import UsageEvent
    from app.models.workspace import Workspace
    from app.models.workspace_invitation import WorkspaceInvitation
    from app.models.workspace_member import WorkspaceMember


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Global user account and authentication identity."""

    __tablename__ = "users"

    # Email addresses are normalized by the application before storage.
    # The functional unique index below additionally protects against
    # case-insensitive duplicates at the database level.
    email: Mapped[str] = mapped_column(
        String(320),
        nullable=False,
    )

    # Nullable to support future OAuth and enterprise identity providers.
    # Password authentication must always use a secure password hash.
    hashed_password: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    # A NULL value means the user's email address has not been verified.
    # A timestamp is more informative than a separate boolean flag.
    email_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    # This relationship records workspaces originally created by this user.
    # It does not determine current workspace ownership; ownership is
    # represented by the WorkspaceMember role.
    created_workspaces: Mapped[list["Workspace"]] = relationship(
        "Workspace",
        back_populates="creator",
        foreign_keys="Workspace.created_by_user_id",
        passive_deletes="all",
    )

    memberships: Mapped[list["WorkspaceMember"]] = relationship(
        "WorkspaceMember",
        back_populates="user",
        foreign_keys="WorkspaceMember.user_id",
        passive_deletes="all",
    )

    sent_invitations: Mapped[list["WorkspaceInvitation"]] = relationship(
        "WorkspaceInvitation",
        back_populates="invited_by",
        foreign_keys="WorkspaceInvitation.invited_by_user_id",
        passive_deletes="all",
    )

    accepted_invitations: Mapped[list["WorkspaceInvitation"]] = relationship(
        "WorkspaceInvitation",
        back_populates="accepted_by",
        foreign_keys="WorkspaceInvitation.accepted_by_user_id",
        passive_deletes="all",
    )

    created_presentations: Mapped[list["Presentation"]] = relationship(
        back_populates="created_by",
        foreign_keys="Presentation.created_by_user_id",
        passive_deletes="all",
    )

    created_versions: Mapped[list["PresentationVersion"]] = relationship(
        back_populates="created_by",
        foreign_keys="PresentationVersion.created_by_user_id",
        passive_deletes="all",
    )

    uploaded_source_documents: Mapped[list["SourceDocument"]] = relationship(
        back_populates="uploaded_by",
        foreign_keys="SourceDocument.uploaded_by_user_id",
        passive_deletes="all",
    )

    discovered_research_sources: Mapped[list["ResearchSource"]] = relationship(
        back_populates="discovered_by",
        foreign_keys="ResearchSource.discovered_by_user_id",
        passive_deletes="all",
    )

    generation_jobs: Mapped[list["GenerationJob"]] = relationship(
        back_populates="requested_by",
        passive_deletes="all",
    )

    exports: Mapped[list["Export"]] = relationship(
        back_populates="requested_by",
        passive_deletes="all",
    )

    usage_events: Mapped[list["UsageEvent"]] = relationship(
        back_populates="user",
        passive_deletes="all",
    )

    __table_args__ = (
        # Enforce case-insensitive email uniqueness in PostgreSQL.
        # This remains effective even if an application path accidentally
        # stores an email address with different capitalization.
        Index(
            "uq_users_email_lower",
            func.lower(email),
            unique=True,
        ),
    )

    def __repr__(self) -> str:
        """Return a concise representation without exposing credentials."""
        return f"User(id={self.id!r}, email={self.email!r})"
