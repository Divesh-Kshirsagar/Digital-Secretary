import uuid
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from core.schemas import StandardResponse
from features.auth.dependencies import get_current_user
from features.users.models import User

from . import schemas
from . import service

router = APIRouter(
    prefix="/api/v1/projects/{project_id}/entities",
    tags=["Entities"],
    dependencies=[Depends(get_current_user)],
)


@router.get("", response_model=StandardResponse[list[schemas.EntityResponse]])
async def list_entities(
    project_id: uuid.UUID,
    context_id: Optional[uuid.UUID] = Query(None, description="Filter by context"),
    db: AsyncSession = Depends(get_db),
):
    entities = await service.get_entities(db, project_id, context_id)
    return StandardResponse(data=entities)


@router.post("", response_model=StandardResponse[schemas.EntityResponse])
async def create_entity(
    project_id: uuid.UUID,
    data: schemas.EntityCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    entity = await service.create_entity(db, project_id, user.id, data)
    return StandardResponse(data=entity)


@router.get(
    "/{entity_id}", response_model=StandardResponse[schemas.EntityDetailResponse]
)
async def get_entity(
    project_id: uuid.UUID, entity_id: uuid.UUID, db: AsyncSession = Depends(get_db)
):
    entity = await service.get_entity_detail(db, project_id, entity_id)
    return StandardResponse(data=entity)


@router.patch("/{entity_id}", response_model=StandardResponse[schemas.EntityResponse])
async def update_entity(
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    data: schemas.EntityUpdate,
    db: AsyncSession = Depends(get_db),
):
    entity = await service.update_entity(db, project_id, entity_id, data)
    return StandardResponse(data=entity)


@router.delete("/{entity_id}", response_model=StandardResponse[None])
async def delete_entity(
    project_id: uuid.UUID, entity_id: uuid.UUID, db: AsyncSession = Depends(get_db)
):
    await service.delete_entity(db, project_id, entity_id)
    return StandardResponse(data=None)


@router.put(
    "/{entity_id}/document",
    response_model=StandardResponse[schemas.EntityDocumentResponse],
)
async def update_document(
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    data: schemas.EntityDocumentUpdate,
    db: AsyncSession = Depends(get_db),
):
    document = await service.update_document(db, project_id, entity_id, data)
    return StandardResponse(data=document)


@router.post(
    "/{entity_id}/assignments",
    response_model=StandardResponse[schemas.EntityAssignmentResponse],
)
async def assign_user(
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    data: schemas.EntityAssignmentCreate,
    db: AsyncSession = Depends(get_db),
):
    assignment = await service.assign_user(db, project_id, entity_id, data)
    return StandardResponse(data=assignment)


@router.post(
    "/query",
    response_model=StandardResponse[list[schemas.EntityResponse]],
)
async def query_entities(
    project_id: uuid.UUID,
    query: schemas.QueryRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Dynamically query entities using filters, sorts, search, and cursor pagination.
    """
    entities = await service.query_entities(db, project_id, query)
    return StandardResponse(data=entities)
