"""
Workspace invitation model for SlideForge AI.

An invitation grants an eligible account the opportunity to join
a workspace. The raw invitation token is never stored; only its
cryptographic hash is persisted.
"""

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.workspace import Workspace


class WorkspaceInvitation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Invitation for a user to join a workspace."""

    __tablename__ = "workspace_invitations"

    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # The application must normalize this address before persistence.
    # Acceptance will require a verified matching account email.
    email: Mapped[str] = mapped_column(
        String(320),
        nullable=False,
    )

    # Invitations cannot grant Owner privileges. Ownership transfers
    # must use a separate, explicitly authorized workflow.
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    # Store only a secure hash of the raw invitation token.
    token_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    invited_by_user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # Remains NULL until an invitation has been accepted.
    accepted_by_user_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="Pending",
        server_default="Pending",
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    accepted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    workspace: Mapped["Workspace"] = relationship(
        "Workspace",
        back_populates="invitations",
        foreign_keys=[workspace_id],
    )

    invited_by: Mapped["User"] = relationship(
        "User",
        back_populates="sent_invitations",
        foreign_keys=[invited_by_user_id],
    )

    accepted_by: Mapped["User | None"] = relationship(
        "User",
        back_populates="accepted_invitations",
        foreign_keys=[accepted_by_user_id],
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('Admin', 'Editor', 'Viewer')",
            name="role",
        ),
        CheckConstraint(
            "status IN ('Pending', 'Accepted', 'Revoked')",
            name="status",
        ),
        Index(
            "ix_workspace_invitations_workspace_id_email",
            "workspace_id",
            "email",
        ),
        Index(
            "ix_workspace_invitations_status_expires_at",
            "status",
            "expires_at",
        ),
    )

    def __repr__(self) -> str:
        """Return a concise representation without exposing token data."""
        return (
            f"WorkspaceInvitation(id={self.id!r}, "
            f"workspace_id={self.workspace_id!r}, "
            f"email={self.email!r}, status={self.status!r})"
        )
