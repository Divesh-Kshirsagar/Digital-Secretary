from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from features.auth.dependencies import get_current_user
from features.users.models import User

from .schemas import (
    EntityRelationshipCreate,
    EntityRelationshipResponse,
    RelationshipNeighborhoodResponse,
)
from .service import create_relationship, get_entity_neighborhood

router = APIRouter(tags=["Relationships"])


@router.post(
    "/api/v1/projects/{project_id}/relationships",
    response_model=EntityRelationshipResponse,
)
async def create_new_relationship(
    project_id: UUID,
    data: EntityRelationshipCreate,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await create_relationship(
        session=session, project_id=project_id, data=data, user_id=current_user.id
    )


@router.get(
    "/api/v1/projects/{project_id}/entities/{entity_id}/neighbors",
    response_model=RelationshipNeighborhoodResponse,
)
async def get_neighbors(
    project_id: UUID,
    entity_id: UUID,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await get_entity_neighborhood(
        session=session, project_id=project_id, entity_id=entity_id
    )
