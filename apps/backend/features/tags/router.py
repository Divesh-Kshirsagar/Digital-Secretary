import uuid
from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from features.auth.dependencies import get_current_user
from features.users.models import User
from core.schemas import StandardResponse
from features.tags.schemas import (
    TagCreate,
    TagUpdate,
    TagResponse,
    EntityTagCreate,
    EntityTagResponse,
)
from features.tags.service import TagService

router = APIRouter(prefix="/api/v1/projects/{project_id}")


@router.post(
    "/tags",
    response_model=StandardResponse[TagResponse],
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": StandardResponse}, 404: {"model": StandardResponse}},
)
async def create_tag(
    project_id: uuid.UUID,
    tag: TagCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TagService(db)
    new_tag = await service.create_tag(project_id, tag, current_user.id)
    return StandardResponse(data=new_tag)


@router.get(
    "/tags",
    response_model=StandardResponse[List[TagResponse]],
    responses={404: {"model": StandardResponse}},
)
async def list_tags(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TagService(db)
    tags = await service.get_tags(project_id, current_user.id)
    return StandardResponse(data=tags)


@router.patch(
    "/tags/{tag_id}",
    response_model=StandardResponse[TagResponse],
    responses={400: {"model": StandardResponse}, 404: {"model": StandardResponse}},
)
async def update_tag(
    project_id: uuid.UUID,
    tag_id: uuid.UUID,
    tag_update: TagUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TagService(db)
    updated_tag = await service.update_tag(
        project_id, tag_id, tag_update, current_user.id
    )
    return StandardResponse(data=updated_tag)


@router.delete(
    "/tags/{tag_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": StandardResponse}},
)
async def delete_tag(
    project_id: uuid.UUID,
    tag_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TagService(db)
    await service.delete_tag(project_id, tag_id, current_user.id)


@router.get(
    "/entities/{entity_id}/tags",
    response_model=StandardResponse[List[EntityTagResponse]],
    responses={404: {"model": StandardResponse}},
)
async def list_entity_tags(
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TagService(db)
    entity_tags = await service.get_entity_tags(project_id, entity_id, current_user.id)
    return StandardResponse(data=entity_tags)


@router.post(
    "/entities/{entity_id}/tags",
    response_model=StandardResponse[EntityTagResponse],
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": StandardResponse}, 404: {"model": StandardResponse}},
)
async def assign_tag_to_entity(
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    assignment: EntityTagCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TagService(db)
    entity_tag = await service.assign_tag_to_entity(
        project_id, entity_id, assignment.tag_id, current_user.id
    )
    return StandardResponse(data=entity_tag)


@router.delete(
    "/entities/{entity_id}/tags/{tag_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: {"model": StandardResponse}},
)
async def remove_tag_from_entity(
    project_id: uuid.UUID,
    entity_id: uuid.UUID,
    tag_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TagService(db)
    await service.remove_tag_from_entity(project_id, entity_id, tag_id, current_user.id)
