from uuid import UUID
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from features.auth.dependencies import get_current_user
from features.users.models import User
from .schemas import SavedViewCreate, SavedViewUpdate, SavedViewResponse
from .service import ViewService

router = APIRouter(tags=["views"])


@router.get(
    "/projects/{project_id}/views",
    response_model=list[SavedViewResponse],
    summary="List saved views for a project",
)
async def list_views(
    project_id: UUID,
    context_id: UUID | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ViewService(db)
    return await service.get_views(project_id, current_user.id, context_id)


@router.post(
    "/projects/{project_id}/views",
    response_model=SavedViewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new saved view",
)
async def create_view(
    project_id: UUID,
    view_in: SavedViewCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ViewService(db)
    return await service.create_view(project_id, current_user.id, view_in)


@router.get(
    "/projects/{project_id}/views/{view_id}",
    response_model=SavedViewResponse,
    summary="Get a saved view",
)
async def get_view(
    project_id: UUID,
    view_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ViewService(db)
    return await service.get_view(project_id, view_id, current_user.id)


@router.patch(
    "/projects/{project_id}/views/{view_id}",
    response_model=SavedViewResponse,
    summary="Update a saved view",
)
async def update_view(
    project_id: UUID,
    view_id: UUID,
    view_in: SavedViewUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ViewService(db)
    return await service.update_view(project_id, view_id, current_user.id, view_in)


@router.delete(
    "/projects/{project_id}/views/{view_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a saved view",
)
async def delete_view(
    project_id: UUID,
    view_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ViewService(db)
    await service.delete_view(project_id, view_id, current_user.id)
