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
)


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
    await session.refresh(assignment)
    return assignment
