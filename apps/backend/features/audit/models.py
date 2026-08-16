from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from core.database import CoreModel


class AuditLog(CoreModel):
    __tablename__ = "audit_logs"

    entity_type = Column(String, nullable=False, index=True)
    entity_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    action = Column(String, nullable=False)  # CREATE, UPDATE, DELETE
    actor_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True
    )
    changes = Column(JSONB, nullable=False, default=dict)


class ActivityLog(CoreModel):
    __tablename__ = "activity_logs"

    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    entity_id = Column(UUID(as_uuid=True), nullable=True, index=True)
    actor_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    action_type = Column(
        String, nullable=False, index=True
    )  # STATUS_CHANGED, CREATED, DELETED
    summary = Column(String, nullable=False)
    metadata_payload = Column(JSONB, nullable=False, default=dict)
