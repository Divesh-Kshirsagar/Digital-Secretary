import uuid
from enum import Enum as PyEnum
from typing import Optional
from sqlalchemy import ForeignKey, String, Text, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.database import CoreModel


class EntityType(str, PyEnum):
    TASK = "TASK"
    REQUIREMENT = "REQUIREMENT"
    DECISION = "DECISION"
    MEETING = "MEETING"
    RISK = "RISK"
    REFERENCE = "REFERENCE"
    NOTE = "NOTE"


class EntityStatus(str, PyEnum):
    DRAFT = "DRAFT"
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    REVIEW = "REVIEW"
    DONE = "DONE"
    CANCELLED = "CANCELLED"


class EntityPriority(str, PyEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"
    NONE = "NONE"


class AssignmentRole(str, PyEnum):
    ASSIGNEE = "ASSIGNEE"
    REVIEWER = "REVIEWER"
    FOLLOWER = "FOLLOWER"


class Entity(CoreModel):
    __tablename__ = "entities"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    context_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("contexts.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default=EntityStatus.DRAFT.value)
    priority: Mapped[str] = mapped_column(String(50), default=EntityPriority.NONE.value)

    creator_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships mapped for convenience
    document: Mapped[Optional["EntityDocument"]] = relationship(
        "EntityDocument",
        back_populates="entity",
        cascade="all, delete-orphan",
        uselist=False,
    )
    schedule: Mapped[Optional["EntitySchedule"]] = relationship(
        "EntitySchedule",
        back_populates="entity",
        cascade="all, delete-orphan",
        uselist=False,
    )
    metadata_store: Mapped[Optional["EntityMetadata"]] = relationship(
        "EntityMetadata",
        back_populates="entity",
        cascade="all, delete-orphan",
        uselist=False,
    )
    assignments: Mapped[list["EntityAssignment"]] = relationship(
        "EntityAssignment", back_populates="entity", cascade="all, delete-orphan"
    )


class EntityDocument(CoreModel):
    __tablename__ = "entity_documents"

    # In 1:1, usually one side shares the primary key, but CoreModel assigns id automatically.
    # To keep it simple, we use the standard id (UUID) from CoreModel and an entity_id FK,
    # OR we override it. We will just let CoreModel do its thing and have a unique entity_id.
    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("entities.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    format: Mapped[str] = mapped_column(String(50), default="MARKDOWN")

    entity: Mapped["Entity"] = relationship("Entity", back_populates="document")


class EntityAssignment(CoreModel):
    __tablename__ = "entity_assignments"

    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(50), nullable=False)

    entity: Mapped["Entity"] = relationship("Entity", back_populates="assignments")


class EntitySchedule(CoreModel):
    __tablename__ = "entity_schedule"

    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("entities.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    start_date: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    due_date: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completed_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    entity: Mapped["Entity"] = relationship("Entity", back_populates="schedule")


class EntityMetadata(CoreModel):
    __tablename__ = "entity_metadata"

    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("entities.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    data: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    entity: Mapped["Entity"] = relationship("Entity", back_populates="metadata_store")
