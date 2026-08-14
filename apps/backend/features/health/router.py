from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from features.auth.dependencies import get_current_user
from features.users.models import User

from .schemas import HealthMetrics
from .service import compute_project_health

router = APIRouter(tags=["Health"])


@router.get(
    "/api/v1/projects/{project_id}/health",
    response_model=HealthMetrics,
)
async def get_project_health(
    project_id: UUID,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await compute_project_health(session=session, project_id=project_id)
