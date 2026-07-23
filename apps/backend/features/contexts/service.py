import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from .models import Context
from .schemas import ContextCreate, ContextUpdate


async def get_contexts_for_project(
    session: AsyncSession, project_id: uuid.UUID
) -> list[Context]:
    stmt = (
        select(Context)
        .where(Context.project_id == project_id, Context.is_deleted == False)
        .order_by(Context.created_at.asc())
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def build_context_tree(contexts: list[Context]) -> list[dict]:
    # Convert ORM to dicts for easy manipulation, or use a schema mapping later
    context_map = {}
    for c in contexts:
        c_dict = {
            "id": c.id,
            "project_id": c.project_id,
            "parent_id": c.parent_id,
            "name": c.name,
            "description": c.description,
            "color": c.color,
            "icon": c.icon,
            "is_deleted": c.is_deleted,
            "created_at": c.created_at,
            "updated_at": c.updated_at,
            "children": [],
        }
        context_map[c.id] = c_dict

    root_contexts = []
    for c in contexts:
        if c.parent_id and c.parent_id in context_map:
            context_map[c.parent_id]["children"].append(context_map[c.id])
        else:
            root_contexts.append(context_map[c.id])

    return root_contexts


async def create_context(
    session: AsyncSession, project_id: uuid.UUID, data: ContextCreate
) -> Context:
    # Validate parent exists and belongs to the same project
    if data.parent_id:
        parent = await session.get(Context, data.parent_id)
        if not parent or parent.is_deleted or parent.project_id != project_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid parent context ID.",
            )

    context = Context(project_id=project_id, **data.model_dump(exclude_unset=True))
    session.add(context)
    await session.commit()
    await session.refresh(context)
    return context


async def update_context(
    session: AsyncSession,
    project_id: uuid.UUID,
    context_id: uuid.UUID,
    data: ContextUpdate,
) -> Context:
    context = await session.get(Context, context_id)
    if not context or context.is_deleted or context.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Context not found in this project.",
        )

    # Cycle detection is important: a context cannot be its own parent,
    # nor a parent of one of its ancestors.
    if data.parent_id:
        if data.parent_id == context_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A context cannot be its own parent.",
            )

        # Traverse up to check for cycles
        current_parent_id = data.parent_id
        while current_parent_id:
            if current_parent_id == context_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Circular context dependency detected.",
                )
            parent = await session.get(Context, current_parent_id)
            if not parent:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid parent context ID.",
                )
            current_parent_id = parent.parent_id

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(context, key, value)

    await session.commit()
    await session.refresh(context)
    return context


async def delete_context(
    session: AsyncSession, project_id: uuid.UUID, context_id: uuid.UUID
):
    context = await session.get(Context, context_id)
    if not context or context.is_deleted or context.project_id != project_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Context not found in this project.",
        )

    # Soft delete
    context.is_deleted = True

    async def mark_deleted_async(ctx_id: uuid.UUID):
        child_stmt = select(Context).where(
            Context.parent_id == ctx_id, Context.is_deleted == False
        )
        child_res = await session.execute(child_stmt)
        children = child_res.scalars().all()
        for child in children:
            child.is_deleted = True
            await mark_deleted_async(child.id)

    await mark_deleted_async(context.id)

    await session.commit()
