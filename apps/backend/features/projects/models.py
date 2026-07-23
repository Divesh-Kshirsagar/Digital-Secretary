import uuid
import enum
from sqlalchemy import String, ForeignKey, Boolean, Enum as SAEnum, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from core.database import CoreModel


# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class ProjectStatus(str, enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class ProjectMemberRole(str, enum.Enum):
    OWNER = "owner"
    MANAGER = "manager"
    CONTRIBUTOR = "contributor"
    VIEWER = "viewer"


class AIAutonomyLevel(str, enum.Enum):
    FULL = "full"  # AI can make changes automatically
    SUGGEST = "suggest"  # AI suggests, user approves
    MANUAL = "manual"  # AI only responds to direct queries


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------


class Project(CoreModel):
    """Root container for all entities. Every project lives inside an Organization."""

    __tablename__ = "projects"

    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[ProjectStatus] = mapped_column(
        SAEnum(ProjectStatus, name="project_status"),
        nullable=False,
        default=ProjectStatus.ACTIVE,
    )
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    preferences: Mapped["ProjectPreferences"] = relationship(
        "ProjectPreferences",
        back_populates="project",
        uselist=False,
        cascade="all, delete-orphan",
    )
    secretary_preferences: Mapped["ProjectSecretaryPreferences"] = relationship(
        "ProjectSecretaryPreferences",
        back_populates="project",
        uselist=False,
        cascade="all, delete-orphan",
    )
    members: Mapped[list["ProjectMember"]] = relationship(
        "ProjectMember", back_populates="project", cascade="all, delete-orphan"
    )


class ProjectPreferences(CoreModel):
    """User-facing project preferences (view, layout, timezone, etc.)."""

    __tablename__ = "project_preferences"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    default_view: Mapped[str] = mapped_column(String(64), default="list")
    default_layout: Mapped[str] = mapped_column(String(64), default="list")
    timezone: Mapped[str] = mapped_column(String(64), default="UTC")
    working_days: Mapped[str] = mapped_column(String(32), default="Mon,Tue,Wed,Thu,Fri")
    theme: Mapped[str | None] = mapped_column(String(64), nullable=True)

    project: Mapped["Project"] = relationship("Project", back_populates="preferences")


class ProjectSecretaryPreferences(CoreModel):
    """AI secretary configuration per project."""

    __tablename__ = "project_secretary_preferences"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    ai_tone: Mapped[str] = mapped_column(String(64), default="professional")
    ai_autonomy_level: Mapped[AIAutonomyLevel] = mapped_column(
        SAEnum(AIAutonomyLevel, name="ai_autonomy_level"),
        default=AIAutonomyLevel.SUGGEST,
    )
    auto_capture: Mapped[bool] = mapped_column(Boolean, default=False)

    project: Mapped["Project"] = relationship(
        "Project", back_populates="secretary_preferences"
    )


class ProjectMember(CoreModel):
    """Project-level membership. Inherits or overrides org-level role."""

    __tablename__ = "project_members"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[ProjectMemberRole] = mapped_column(
        SAEnum(ProjectMemberRole, name="project_member_role"),
        nullable=False,
        default=ProjectMemberRole.CONTRIBUTOR,
    )

    project: Mapped["Project"] = relationship("Project", back_populates="members")
