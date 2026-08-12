import uuid
from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from core.database import CoreModel


class Tag(CoreModel):
    __tablename__ = "tags"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    color: Mapped[str] = mapped_column(String(50), default="blue")

    # Relationships
    entity_links: Mapped[list["EntityTag"]] = relationship(
        "EntityTag", back_populates="tag", cascade="all, delete-orphan"
    )


class EntityTag(CoreModel):
    __tablename__ = "entity_tags"

    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tag_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tags.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Relationships
    tag: Mapped["Tag"] = relationship("Tag", back_populates="entity_links")
    entity: Mapped["Entity"] = relationship(
        "Entity", backref="tags", foreign_keys=[entity_id]
    )
