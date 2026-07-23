import uuid
from enum import Enum as PyEnum
from sqlalchemy import ForeignKey, String, DateTime, Float, CheckConstraint, Index, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.database import CoreModel


class RelationshipType(str, PyEnum):
    DEPENDS_ON = "DEPENDS_ON"
    BLOCKS = "BLOCKS"
    IMPLEMENTS = "IMPLEMENTS"
    REFERENCES = "REFERENCES"
    MENTIONS = "MENTIONS"
    AFFECTS = "AFFECTS"
    RELATED_TO = "RELATED_TO"


class CreatedSource(str, PyEnum):
    USER = "USER"
    AI = "AI"
    RULE_ENGINE = "RULE_ENGINE"
    IMPORT = "IMPORT"
    INTEGRATION = "INTEGRATION"


class EntityRelationship(CoreModel):
    __tablename__ = "entity_relationships"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    relationship_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )

    created_source: Mapped[str] = mapped_column(
        String(50), nullable=False, default=CreatedSource.USER.value
    )
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    deleted_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    deleted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "source_entity_id != target_entity_id", name="check_no_self_reference"
        ),
        Index(
            "ix_entity_relationships_project_source",
            "project_id",
            "source_entity_id",
        ),
        Index(
            "ix_entity_relationships_project_target",
            "project_id",
            "target_entity_id",
        ),
        Index(
            "uix_active_relationship",
            "source_entity_id",
            "target_entity_id",
            "relationship_type",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
    )

    # Note: relationships to `Entity` can be accessed dynamically via querying,
    # or by explicit relationships if loaded in the same registry.
    source_entity: Mapped["Entity"] = relationship(
        "Entity", foreign_keys=[source_entity_id]
    )
    target_entity: Mapped["Entity"] = relationship(
        "Entity", foreign_keys=[target_entity_id]
    )
