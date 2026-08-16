import uuid
from sqlalchemy import event
from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import get_history
from features.audit.models import AuditLog, ActivityLog
from features.entities.models import Entity
from features.projects.models import Project


def _get_actor_id(session: Session) -> uuid.UUID | None:
    # We can inject current user into session.info in our get_db dependency
    return session.info.get("current_user_id")


def _get_project_id_for_model(obj) -> uuid.UUID | None:
    if isinstance(obj, Entity):
        return obj.project_id
    elif isinstance(obj, Project):
        return obj.id
    elif hasattr(obj, "project_id"):
        return obj.project_id
    return None


@event.listens_for(Session, "before_flush")
def receive_before_flush(session: Session, flush_context, instances):
    actor_id = _get_actor_id(session)

    new_logs = []

    # Process Inserts
    for obj in session.new:
        if obj.__tablename__ in ("audit_logs", "activity_logs", "users"):
            continue

        if getattr(obj, "id", None) is None:
            obj.id = uuid.uuid7()

        changes = {}
        for attr in obj.__mapper__.attrs:
            val = getattr(obj, attr.key)
            if (
                val is not None
                and not attr.key.startswith("_")
                and hasattr(attr, "columns")
            ):
                # Basic types only, no relationships
                if isinstance(val, (uuid.UUID, int, float, str, bool)):
                    changes[attr.key] = {"new": str(val)}

        audit = AuditLog(
            entity_type=obj.__tablename__,
            entity_id=obj.id,
            action="CREATE",
            actor_id=actor_id,
            changes=changes,
        )
        new_logs.append(audit)

        project_id = _get_project_id_for_model(obj)
        if project_id and isinstance(obj, Entity):
            activity = ActivityLog(
                project_id=project_id,
                entity_id=obj.id,
                actor_id=actor_id,
                action_type="ENTITY_CREATED",
                summary=f"created entity: {obj.title}",
                metadata_payload={"entity_type": obj.type},
            )
            new_logs.append(activity)

    # Process Updates
    for obj in session.dirty:
        if obj.__tablename__ in ("audit_logs", "activity_logs", "users"):
            continue

        changes = {}
        status_changed = False
        new_status = None

        for attr in obj.__mapper__.attrs:
            if not hasattr(attr, "columns"):
                continue
            history = get_history(obj, attr.key)
            if history.has_changes():
                old_val = history.deleted[0] if history.deleted else None
                new_val = history.added[0] if history.added else None

                # Only log simple types
                if old_val != new_val and (
                    isinstance(new_val, (uuid.UUID, int, float, str, bool, type(None)))
                    or isinstance(
                        old_val, (uuid.UUID, int, float, str, bool, type(None))
                    )
                ):
                    changes[attr.key] = {
                        "old": str(old_val) if old_val is not None else None,
                        "new": str(new_val) if new_val is not None else None,
                    }
                    if attr.key == "status" and isinstance(obj, Entity):
                        status_changed = True
                        new_status = new_val

        if changes:
            # Check if this is a soft delete
            if "is_deleted" in changes and changes["is_deleted"]["new"] == "True":
                action = "DELETE"
                # If deleted, the activity log should be for delete
                project_id = _get_project_id_for_model(obj)
                if project_id and isinstance(obj, Entity):
                    new_logs.append(
                        ActivityLog(
                            project_id=project_id,
                            entity_id=obj.id,
                            actor_id=actor_id,
                            action_type="ENTITY_DELETED",
                            summary=f"deleted entity: {obj.title}",
                        )
                    )
            else:
                action = "UPDATE"
                if status_changed:
                    project_id = _get_project_id_for_model(obj)
                    if project_id and isinstance(obj, Entity):
                        new_logs.append(
                            ActivityLog(
                                project_id=project_id,
                                entity_id=obj.id,
                                actor_id=actor_id,
                                action_type="STATUS_CHANGED",
                                summary=f"changed status to {new_status}",
                            )
                        )

            audit = AuditLog(
                entity_type=obj.__tablename__,
                entity_id=obj.id,
                action=action,
                actor_id=actor_id,
                changes=changes,
            )
            new_logs.append(audit)

    # Process actual Deletes (though we mostly use soft-delete)
    for obj in session.deleted:
        if obj.__tablename__ in ("audit_logs", "activity_logs", "users"):
            continue

        audit = AuditLog(
            entity_type=obj.__tablename__,
            entity_id=obj.id,
            action="HARD_DELETE",
            actor_id=actor_id,
            changes={},
        )
        new_logs.append(audit)

    # Add all generated logs to the session before flush finishes
    for log in new_logs:
        session.add(log)
