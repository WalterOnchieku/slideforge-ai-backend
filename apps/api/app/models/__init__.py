"""
SQLAlchemy models package.

Import models here so their table definitions are registered
with the shared Base.metadata before Alembic autogeneration.
"""

from app.models.export import Export
from app.models.generation_job import GenerationJob
from app.models.presentation import Presentation
from app.models.presentation_version import PresentationVersion
from app.models.research_source import ResearchSource
from app.models.slide import Slide
from app.models.slide_citation import SlideCitation
from app.models.source_document import SourceDocument
from app.models.theme import Theme
from app.models.usage_event import UsageEvent
from app.models.user import User
from app.models.workspace import Workspace
from app.models.workspace_invitation import WorkspaceInvitation
from app.models.workspace_member import WorkspaceMember

__all__ = [
    "Export",
    "GenerationJob",
    "Presentation",
    "PresentationVersion",
    "ResearchSource",
    "Slide",
    "SlideCitation",
    "SourceDocument",
    "Theme",
    "UsageEvent",
    "User",
    "Workspace",
    "WorkspaceInvitation",
    "WorkspaceMember",
]
