from uuid import UUID
from dataclasses import dataclass
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from fastapi import HTTPException
from core.database import AsyncSession

from features.entities.models import Entity, EntityType
from .models import EntityRelationship, RelationshipType, CreatedSource
from .schemas import EntityRelationshipCreate


@dataclass
class RelationshipInvariant:
    type: RelationshipType
    forward_label: str
    reverse_label: str
    directed: bool
    symmetric: bool
    allows_cycles: bool
    cross_project: bool
    affects_health: bool


RELATIONSHIP_INVARIANTS = {
    RelationshipType.DEPENDS_ON: RelationshipInvariant(
        type=RelationshipType.DEPENDS_ON,
        forward_label="Depends On",
        reverse_label="Required By",
        directed=True,
        symmetric=False,
        allows_cycles=False,
        cross_project=False,
        affects_health=True,
    ),
    RelationshipType.BLOCKS: RelationshipInvariant(
        type=RelationshipType.BLOCKS,
        forward_label="Blocks",
        reverse_label="Blocked By",
        directed=True,
        symmetric=False,
        allows_cycles=False,
        cross_project=False,
        affects_health=True,
    ),
    RelationshipType.IMPLEMENTS: RelationshipInvariant(
        type=RelationshipType.IMPLEMENTS,
        forward_label="Implements",
        reverse_label="Implemented By",
        directed=True,
        symmetric=False,
        allows_cycles=False,
        cross_project=False,
        affects_health=True,
    ),
    RelationshipType.REFERENCES: RelationshipInvariant(
        type=RelationshipType.REFERENCES,
        forward_label="References",
        reverse_label="Referenced By",
        directed=True,
        symmetric=False,
        allows_cycles=True,
        cross_project=False,
        affects_health=False,
    ),
    RelationshipType.MENTIONS: RelationshipInvariant(
        type=RelationshipType.MENTIONS,
        forward_label="Mentions",
        reverse_label="Mentioned In",
        directed=True,
        symmetric=False,
        allows_cycles=True,
        cross_project=False,
        affects_health=False,
    ),
    RelationshipType.AFFECTS: RelationshipInvariant(
        type=RelationshipType.AFFECTS,
        forward_label="Affects",
        reverse_label="Affected By",
        directed=True,
        symmetric=False,
        allows_cycles=True,
        cross_project=False,
        affects_health=True,
    ),
    RelationshipType.RELATED_TO: RelationshipInvariant(
        type=RelationshipType.RELATED_TO,
        forward_label="Related To",
        reverse_label="Related To",
        directed=False,
        symmetric=True,
        allows_cycles=True,
        cross_project=False,
        affects_health=False,
    ),
}


async def _check_cycle(
    session: AsyncSession,
    project_id: UUID,
    start_id: UUID,
    end_id: UUID,
    rel_type: RelationshipType,
) -> bool:
    """
    Checks if there is an existing path from start_id to end_id of the given relationship_type.
    We are trying to add a new edge `end_id -> start_id`. If `start_id -> ... -> end_id` exists, it's a cycle.
    Uses BFS iteratively.
    """
    visited = set()
    queue = [start_id]

    while queue:
        current_id = queue.pop(0)
        if current_id == end_id:
            return True  # Cycle detected!

        visited.add(current_id)

        # Find all outgoing edges from current_id
        stmt = select(EntityRelationship.target_entity_id).where(
            and_(
                EntityRelationship.project_id == project_id,
                EntityRelationship.source_entity_id == current_id,
                EntityRelationship.relationship_type == rel_type.value,
                EntityRelationship.deleted_at.is_(None),
            )
        )
        result = await session.execute(stmt)
        next_nodes = result.scalars().all()

        for next_node in next_nodes:
            if next_node not in visited and next_node not in queue:
                queue.append(next_node)

    return False


def _validate_type_cardinality(
    source_type: str, target_type: str, rel_type: RelationshipType
):
    """
    Enforces the forbidden/allowed cardinality rules between specific entity types.
    """
    s = EntityType(source_type)
    t = EntityType(target_type)

    if rel_type == RelationshipType.IMPLEMENTS:
        if s == EntityType.TASK and t == EntityType.TASK:
            raise HTTPException(
                status_code=400, detail="A Task cannot implement another Task."
            )
        if s == EntityType.REQUIREMENT:
            raise HTTPException(
                status_code=400, detail="A Requirement cannot implement another entity."
            )

    if rel_type == RelationshipType.DEPENDS_ON:
        if s == EntityType.REQUIREMENT and t == EntityType.REQUIREMENT:
            raise HTTPException(
                status_code=400,
                detail="Requirements cannot depend on requirements directly. They are decomposed via contexts.",
            )


async def create_relationship(
    session: AsyncSession,
    project_id: UUID,
    data: EntityRelationshipCreate,
    user_id: UUID | None = None,
    created_source: CreatedSource = CreatedSource.USER,
) -> EntityRelationship:
    if data.source_entity_id == data.target_entity_id:
        raise HTTPException(
            status_code=400, detail="Self-referential relationships are not allowed."
        )

    invariant = RELATIONSHIP_INVARIANTS[data.relationship_type]

    # 1. Fetch both entities and verify they exist in this project
    stmt = select(Entity).where(
        Entity.id.in_([data.source_entity_id, data.target_entity_id]),
        Entity.project_id == project_id,
        Entity.is_deleted == False,
    )
    result = await session.execute(stmt)
    entities = {e.id: e for e in result.scalars().all()}

    if len(entities) != 2:
        raise HTTPException(
            status_code=404, detail="One or both entities not found in this project."
        )

    source_entity = entities[data.source_entity_id]
    target_entity = entities[data.target_entity_id]

    # 2. Type/Cardinality validations
    _validate_type_cardinality(
        source_entity.type, target_entity.type, data.relationship_type
    )

    # 3. Handle Symmetric Types (e.g. RELATED_TO)
    actual_source_id = data.source_entity_id
    actual_target_id = data.target_entity_id

    if invariant.symmetric:
        # Sort UUIDs to always store the edge in a deterministic direction
        # so that querying is easy and unique constraint holds regardless of insertion order.
        if str(data.source_entity_id) > str(data.target_entity_id):
            actual_source_id, actual_target_id = (
                data.target_entity_id,
                data.source_entity_id,
            )

    # 4. Check for existing active edge
    existing_stmt = select(EntityRelationship).where(
        and_(
            EntityRelationship.project_id == project_id,
            EntityRelationship.source_entity_id == actual_source_id,
            EntityRelationship.target_entity_id == actual_target_id,
            EntityRelationship.relationship_type == data.relationship_type.value,
            EntityRelationship.deleted_at.is_(None),
        )
    )
    existing_edge = (await session.execute(existing_stmt)).scalar_one_or_none()
    if existing_edge:
        raise HTTPException(status_code=409, detail="This relationship already exists.")

    # 5. Cycle Prevention
    if not invariant.allows_cycles:
        # We want to add: actual_source_id -> actual_target_id
        # We must ensure there is no path from actual_target_id -> actual_source_id
        has_cycle = await _check_cycle(
            session,
            project_id,
            start_id=actual_target_id,
            end_id=actual_source_id,
            rel_type=data.relationship_type,
        )
        if has_cycle:
            raise HTTPException(
                status_code=400,
                detail=f"Adding this relationship creates a cyclic dependency for type {data.relationship_type.value}.",
            )

    # 6. Create Edge
    new_rel = EntityRelationship(
        project_id=project_id,
        source_entity_id=actual_source_id,
        target_entity_id=actual_target_id,
        relationship_type=data.relationship_type.value,
        created_source=created_source.value,
        created_by=user_id,
        confidence=data.confidence,
    )
    session.add(new_rel)
    # Don't commit, let the router's DI handle commit.
    await session.flush()
    await session.refresh(new_rel)

    from features.rules.engine import evaluate_entity

    await evaluate_entity(session, actual_source_id)
    await evaluate_entity(session, actual_target_id)

    # Load relationships for response
    new_rel.source_entity = source_entity
    new_rel.target_entity = target_entity

    return new_rel


async def get_entity_neighborhood(
    session: AsyncSession, project_id: UUID, entity_id: UUID
):
    # Incoming (where entity is target)
    incoming_stmt = (
        select(EntityRelationship)
        .options(
            selectinload(EntityRelationship.source_entity),
            selectinload(EntityRelationship.target_entity),
        )
        .where(
            EntityRelationship.project_id == project_id,
            EntityRelationship.target_entity_id == entity_id,
            EntityRelationship.deleted_at.is_(None),
        )
    )

    # Outgoing (where entity is source)
    outgoing_stmt = (
        select(EntityRelationship)
        .options(
            selectinload(EntityRelationship.source_entity),
            selectinload(EntityRelationship.target_entity),
        )
        .where(
            EntityRelationship.project_id == project_id,
            EntityRelationship.source_entity_id == entity_id,
            EntityRelationship.deleted_at.is_(None),
        )
    )

    incoming = list((await session.execute(incoming_stmt)).scalars().all())
    outgoing = list((await session.execute(outgoing_stmt)).scalars().all())

    # Correct symmetric relationships from the perspective of this entity
    # If A RELATED_TO B (stored as A->B), and we are B, it shows up in "incoming".
    # But semantically it's bi-directional. The frontend will group it as "Related To".
    # For now, we'll just return raw incoming/outgoing and the frontend will map them.

    return {"entity_id": entity_id, "incoming": incoming, "outgoing": outgoing}
