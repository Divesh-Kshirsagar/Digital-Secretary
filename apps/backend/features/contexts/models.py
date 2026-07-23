import uuid
from sqlalchemy import String, ForeignKey, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from core.database import CoreModel


class Context(CoreModel):
    """
    Contexts form a dynamic, hierarchical grouping mechanism (replacing sprints/tags/modules).
    An entity can belong to multiple contexts.
    """

    __tablename__ = "contexts"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("contexts.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    color: Mapped[str | None] = mapped_column(String(64), nullable=True)
    icon: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    children: Mapped[list["Context"]] = relationship(
        "Context",
        back_populates="parent",
        cascade="all, delete-orphan",
    )
    parent: Mapped["Context | None"] = relationship(
        "Context", back_populates="children", remote_side="Context.id"
    )

    # We define project relationship via backref from Project (or define it here)
    # But since project is defined in features.projects, we avoid tight circular imports
    # if not strictly necessary.
