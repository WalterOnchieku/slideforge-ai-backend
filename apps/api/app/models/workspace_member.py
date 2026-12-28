"""
Workspace membership model for SlideForge AI.

WorkspaceMember is the association between a global User account
and a Workspace. It is the authoritative source of workspace-level
membership status and permissions.
"""

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.workspace import Workspace


class WorkspaceMember(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A user's membership and role within a workspace."""

    __tablename__ = "workspace_members"

    workspace_id: Mapped[UUID] = mapped_column(
        ForeignKey("workspaces.id", ondelete="RESTRICT"),
        nullable=False,
    )

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    # Roles are stored as strings rather than PostgreSQL ENUM types.
    # This makes future role changes easier to manage through migrations.
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    # Records when the membership was established. This is separate
    # from created_at, which is maintained by the shared timestamp mixin.
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=func.now(),
        server_default=func.now(),
    )

    workspace: Mapped["Workspace"] = relationship(
        "Workspace",
        back_populates="members",
        foreign_keys=[workspace_id],
    )

    user: Mapped["User"] = relationship(
        "User",
        back_populates="memberships",
        foreign_keys=[user_id],
    )

    __table_args__ = (
        UniqueConstraint(
            "workspace_id",
            "user_id",
            name="workspace_user",
        ),
        CheckConstraint(
            "role IN ('Owner', 'Admin', 'Editor', 'Viewer')",
            name="role",
        ),
        Index(
            "ix_workspace_members_user_id",
            "user_id",
        ),
    )

    def __repr__(self) -> str:
        """Return a concise membership representation."""
        return (
            f"WorkspaceMember(id={self.id!r}, "
            f"workspace_id={self.workspace_id!r}, "
            f"user_id={self.user_id!r}, role={self.role!r})"
        )
