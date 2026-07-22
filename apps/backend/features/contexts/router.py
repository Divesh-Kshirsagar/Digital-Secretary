import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from core.schemas import StandardResponse
from features.auth.dependencies import get_current_user
from features.projects.dependencies import require_project_member
from . import schemas
from . import service

router = APIRouter(
    prefix="/api/v1/projects/{project_id}/contexts",
    tags=["Contexts"],
    dependencies=[Depends(get_current_user)] # Also needs project member access
)

@router.get("", response_model=StandardResponse[list[schemas.ContextTreeResponse] | list[schemas.ContextResponse]])
async def list_contexts(
    project_id: uuid.UUID,
    tree: bool = Query(True, description="Return as a nested tree"),
    db: AsyncSession = Depends(get_db),
    _ = Depends(require_project_member)
):
    contexts = await service.get_contexts_for_project(db, project_id)
    if tree:
        data = await service.build_context_tree(contexts)
        return StandardResponse(data=data)
    else:
        return StandardResponse(data=contexts)


@router.post("", response_model=StandardResponse[schemas.ContextResponse])
async def create_context(
    project_id: uuid.UUID,
    data: schemas.ContextCreate,
    db: AsyncSession = Depends(get_db),
    _ = Depends(require_project_member)
):
    context = await service.create_context(db, project_id, data)
    return StandardResponse(data=context)


@router.patch("/{context_id}", response_model=StandardResponse[schemas.ContextResponse])
async def update_context(
    project_id: uuid.UUID,
    context_id: uuid.UUID,
    data: schemas.ContextUpdate,
    db: AsyncSession = Depends(get_db),
    _ = Depends(require_project_member)
):
    context = await service.update_context(db, project_id, context_id, data)
    return StandardResponse(data=context)


@router.delete("/{context_id}", response_model=StandardResponse[None])
async def delete_context(
    project_id: uuid.UUID,
    context_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _ = Depends(require_project_member)
):
    await service.delete_context(db, project_id, context_id)
    return StandardResponse(data=None)
