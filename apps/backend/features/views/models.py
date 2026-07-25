import uuid
from enum import Enum as PyEnum
from typing import Any
from sqlalchemy import String, Boolean, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from core.database import CoreModel


class LayoutType(str, PyEnum):
    TABLE = "TABLE"
    BOARD = "BOARD"
    LIST = "LIST"
    TIMELINE = "TIMELINE"
    CALENDAR = "CALENDAR"
    GRAPH = "GRAPH"


class SavedView(CoreModel):
    __tablename__ = "saved_views"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    context_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("contexts.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_system: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    layout_type: Mapped[str] = mapped_column(
        String(50), default=LayoutType.TABLE.value, nullable=False
    )

    # Configuration for filters, sorts, grouping, and display columns/options
    config: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

    creator_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
