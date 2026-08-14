import uuid
from datetime import datetime, timezone, timedelta
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from features.entities.models import (
    Entity,
    EntityMetadata,
    EntityType,
    EntityStatus,
)
from features.relationships.models import EntityRelationship, RelationshipType


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


async def evaluate_entity(
    session: AsyncSession, entity_id: uuid.UUID
) -> dict[str, Any]:
    """
    Evaluates deterministic rules for an entity and updates its EntityMetadata.
    Returns the computed rules payload.
    """
    now = _utc_now()
    violations: dict[str, Any] = {}

    stmt = (
        select(Entity)
        .where(Entity.id == entity_id)
        .options(
            selectinload(Entity.schedule),
            selectinload(Entity.metadata_store),
            selectinload(Entity.assignments),
        )
    )
    res = await session.execute(stmt)
    entity = res.scalars().first()
    if not entity:
        return {}

    # Common active check
    is_active = entity.status not in (
        EntityStatus.DONE.value,
        EntityStatus.CANCELLED.value,
    )

    # 1. Overdue
    if is_active and entity.schedule and entity.schedule.due_date:
        due_date = entity.schedule.due_date
        # If naive, assume UTC
        if due_date.tzinfo is None:
            due_date = due_date.replace(tzinfo=timezone.utc)

        if due_date < now:
            delta = now - due_date
            violations["is_overdue"] = True
            violations["days_overdue"] = delta.days

    # 2. No Owner
    if is_active and entity.type in (
        EntityType.TASK.value,
        EntityType.REQUIREMENT.value,
    ):
        if not entity.assignments:
            violations["no_owner"] = True

    # 3. Stale
    # If it's TODO, IN_PROGRESS, REVIEW and updated_at is > 14 days ago
    if entity.status in (
        EntityStatus.TODO.value,
        EntityStatus.IN_PROGRESS.value,
        EntityStatus.REVIEW.value,
    ):
        updated_at = entity.updated_at
        if updated_at.tzinfo is None:
            updated_at = updated_at.replace(tzinfo=timezone.utc)

        if (now - updated_at) > timedelta(days=14):
            violations["is_stale"] = True

    # 4. Blocked
    if is_active:
        # Check relationships where this entity DEPENDS_ON another, or another BLOCKS this entity.
        # (A) entity DEPENDS_ON X
        stmt1 = (
            select(EntityRelationship)
            .where(
                EntityRelationship.source_entity_id == entity.id,
                EntityRelationship.relationship_type
                == RelationshipType.DEPENDS_ON.value,
                EntityRelationship.deleted_at.is_(None),
            )
            .options(selectinload(EntityRelationship.target_entity))
        )

        # (B) X BLOCKS entity
        stmt2 = (
            select(EntityRelationship)
            .where(
                EntityRelationship.target_entity_id == entity.id,
                EntityRelationship.relationship_type == RelationshipType.BLOCKS.value,
                EntityRelationship.deleted_at.is_(None),
            )
            .options(selectinload(EntityRelationship.source_entity))
        )

        blocking_entities = []

        res1 = await session.execute(stmt1)
        for rel in res1.scalars():
            if rel.target_entity.status not in (
                EntityStatus.DONE.value,
                EntityStatus.CANCELLED.value,
            ):
                blocking_entities.append(str(rel.target_entity_id))

        res2 = await session.execute(stmt2)
        for rel in res2.scalars():
            if rel.source_entity.status not in (
                EntityStatus.DONE.value,
                EntityStatus.CANCELLED.value,
            ):
                blocking_entities.append(str(rel.source_entity_id))

        if blocking_entities:
            violations["is_blocked"] = True
            violations["blocking_entities"] = list(set(blocking_entities))

    # Add metadata about evaluation
    violations["last_evaluated_at"] = now.isoformat()

    # Update metadata store
    if not entity.metadata_store:
        metadata = EntityMetadata(entity_id=entity.id, data={"sys_rules": violations})
        session.add(metadata)
        entity.metadata_store = metadata
    else:
        # Make a copy to ensure SQLAlchemy detects the mutation
        data = dict(entity.metadata_store.data)
        data["sys_rules"] = violations
        entity.metadata_store.data = data

    return violations


async def evaluate_project_rules(session: AsyncSession, project_id: uuid.UUID):
    """
    Evaluates rules for all active entities in a project.
    Used by background cron jobs.
    """
    stmt = (
        select(Entity)
        .where(
            Entity.project_id == project_id,
            Entity.is_deleted == False,
            Entity.status.notin_(
                [EntityStatus.DONE.value, EntityStatus.CANCELLED.value]
            ),
        )
        .options(
            selectinload(Entity.schedule),
            selectinload(Entity.metadata_store),
            selectinload(Entity.assignments),
        )
    )

    result = await session.execute(stmt)
    entities = result.scalars().all()

    for entity in entities:
        await evaluate_entity(session, entity.id)

    await session.commit()
