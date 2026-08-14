import uuid
from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from features.projects.models import Project
from features.contexts.models import Context
from .models import (
    Entity,
    EntityDocument,
    EntityAssignment,
    EntitySchedule,
    EntityMetadata,
)
from .schemas import (
    EntityCreate,
    EntityUpdate,
    EntityDocumentUpdate,
    EntityAssignmentCreate,
    QueryRequest,
    FilterOperator,
    LogicalOperator,
)
from sqlalchemy import or_, and_, cast, String


async def _require_project(session: AsyncSession, project_id: uuid.UUID) -> Project:
    project = await session.get(Project, project_id)
    if not project or project.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found."
        )
    return project


async def _require_context(
    session: AsyncSession, project_id: uuid.UUID, context_id: uuid.UUID
) -> Context:
    context = await session.get(Context, context_id)
    if not context or context.is_deleted or context.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid context ID for this project.",
        )
    return context


async def get_entities(
    session: AsyncSession, project_id: uuid.UUID, context_id: Optional[uuid.UUID] = None
) -> list[Entity]:
    await _require_project(session, project_id)

    stmt = select(Entity).where(
        Entity.project_id == project_id, Entity.is_deleted == False
    )
    if context_id:
        stmt = stmt.where(Entity.context_id == context_id)

    stmt = stmt.order_by(Entity.created_at.desc())
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def get_entity_detail(
    session: AsyncSession, project_id: uuid.UUID, entity_id: uuid.UUID
) -> Entity:
    await _require_project(session, project_id)

    stmt = (
        select(Entity)
        .options(
            selectinload(Entity.document),
            selectinload(Entity.schedule),
            selectinload(Entity.metadata_store),
            selectinload(Entity.assignments),
        )
        .where(
            Entity.id == entity_id,
            Entity.project_id == project_id,
            Entity.is_deleted == False,
        )
    )
    result = await session.execute(stmt)
    entity = result.scalars().first()

    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entity not found."
        )

    return entity


async def create_entity(
    session: AsyncSession,
    project_id: uuid.UUID,
    creator_id: uuid.UUID,
    data: EntityCreate,
) -> Entity:
    await _require_project(session, project_id)

    if data.context_id:
        await _require_context(session, project_id, data.context_id)

    # 1. Create Core Entity
    entity = Entity(
        project_id=project_id,
        creator_id=creator_id,
        **data.model_dump(exclude_unset=True),
    )
    session.add(entity)
    await session.commit()
    await session.refresh(entity)

    # 2. Automatically create empty related tables (Document, Schedule, Metadata)
    document = EntityDocument(entity_id=entity.id, content="", format="MARKDOWN")
    schedule = EntitySchedule(entity_id=entity.id)
    metadata = EntityMetadata(entity_id=entity.id, data={})

    session.add_all([document, schedule, metadata])
    await session.commit()

    from features.rules.engine import evaluate_entity

    await evaluate_entity(session, entity.id)
    await session.commit()

    await session.refresh(entity)
    return entity


async def update_entity(
    session: AsyncSession,
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    data: EntityUpdate,
) -> Entity:
    entity = await get_entity_detail(session, project_id, entity_id)

    if data.context_id and data.context_id != entity.context_id:
        await _require_context(session, project_id, data.context_id)

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(entity, key, value)

    await session.commit()

    from features.rules.engine import evaluate_entity

    await evaluate_entity(session, entity.id)
    await session.commit()

    await session.refresh(entity)
    return entity


async def delete_entity(
    session: AsyncSession, project_id: uuid.UUID, entity_id: uuid.UUID
):
    entity = await get_entity_detail(session, project_id, entity_id)
    entity.is_deleted = True
    await session.commit()


async def update_document(
    session: AsyncSession,
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    data: EntityDocumentUpdate,
) -> EntityDocument:
    # Validate existence and ownership
    await get_entity_detail(session, project_id, entity_id)

    stmt = select(EntityDocument).where(EntityDocument.entity_id == entity_id)
    result = await session.execute(stmt)
    document = result.scalars().first()

    if not document:
        # Fallback if somehow it wasn't created
        document = EntityDocument(
            entity_id=entity_id, content=data.content, format="MARKDOWN"
        )
        session.add(document)
    else:
        document.content = data.content

    await session.commit()
    await session.refresh(document)
    return document


async def assign_user(
    session: AsyncSession,
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    data: EntityAssignmentCreate,
) -> EntityAssignment:
    await get_entity_detail(session, project_id, entity_id)

    # Minimal check for duplicates:
    stmt = select(EntityAssignment).where(
        EntityAssignment.entity_id == entity_id,
        EntityAssignment.user_id == data.user_id,
        EntityAssignment.role == data.role,
    )
    result = await session.execute(stmt)
    existing = result.scalars().first()
    if existing:
        return existing

    assignment = EntityAssignment(
        entity_id=entity_id, user_id=data.user_id, role=data.role
    )
    session.add(assignment)
    await session.commit()

    from features.rules.engine import evaluate_entity

    await evaluate_entity(session, entity_id)
    await session.commit()

    await session.refresh(assignment)
    return assignment


async def query_entities(
    session: AsyncSession, project_id: uuid.UUID, query: QueryRequest
) -> list[Entity]:
    await _require_project(session, project_id)

    stmt = select(Entity).where(
        Entity.project_id == project_id, Entity.is_deleted == False
    )

    # 1. Search
    if query.search:
        search_term = f"%{query.search}%"
        stmt = stmt.where(Entity.title.ilike(search_term))

    # 2. Filters
    conditions = []
    for f in query.filters:
        # Determine model and field
        model_attr = None
        if f.field.startswith("metadata."):
            meta_key = f.field.split(".", 1)[1]
            stmt = stmt.outerjoin(EntityMetadata, Entity.id == EntityMetadata.entity_id)
            model_attr = EntityMetadata.data[meta_key].astext
        elif hasattr(Entity, f.field):
            model_attr = getattr(Entity, f.field)

        if model_attr is None:
            continue

        if f.operator in [
            FilterOperator.EQ,
            FilterOperator.NEQ,
            FilterOperator.IN,
            FilterOperator.NIN,
        ]:
            if f.field in ["type", "status", "priority"]:
                if isinstance(f.value, list):
                    f.value = [str(v).upper() for v in f.value]
                else:
                    f.value = str(f.value).upper()

        if f.operator == FilterOperator.EQ:
            conditions.append(model_attr == str(f.value))
        elif f.operator == FilterOperator.NEQ:
            conditions.append(model_attr != str(f.value))
        elif f.operator == FilterOperator.IN:
            conditions.append(model_attr.in_([str(v) for v in f.value]))
        elif f.operator == FilterOperator.NIN:
            conditions.append(model_attr.not_in([str(v) for v in f.value]))
        elif f.operator == FilterOperator.CONTAINS:
            if f.field.startswith("metadata."):
                # Assuming the value in metadata is an array
                conditions.append(EntityMetadata.data[meta_key].contains(f.value))
            else:
                conditions.append(cast(model_attr, String).ilike(f"%{f.value}%"))

    if conditions:
        if query.logical_operator == LogicalOperator.AND:
            stmt = stmt.where(and_(*conditions))
        else:
            stmt = stmt.where(or_(*conditions))

    # 3. Cursor Pagination
    # For MVP, we simply sort by created_at or id. Using ID since UUIDv7 is sortable
    if query.cursor:
        # Determine direction of cursor from sort
        direction = query.sort[0].direction if query.sort else "desc"
        if direction == "desc":
            stmt = stmt.where(Entity.id < query.cursor)
        else:
            stmt = stmt.where(Entity.id > query.cursor)

    # 4. Sorting
    if query.sort:
        for s in query.sort:
            if hasattr(Entity, s.field):
                attr = getattr(Entity, s.field)
                if s.direction == "desc":
                    stmt = stmt.order_by(attr.desc())
                else:
                    stmt = stmt.order_by(attr.asc())
    else:
        stmt = stmt.order_by(Entity.id.desc())

    # 5. Limit
    stmt = stmt.limit(query.limit)

    # Eager load related to avoid N+1 if needed for display
    stmt = stmt.options(
        selectinload(Entity.metadata_store),
        selectinload(Entity.schedule),
    )

    result = await session.execute(stmt)
    return list(result.scalars().all())
