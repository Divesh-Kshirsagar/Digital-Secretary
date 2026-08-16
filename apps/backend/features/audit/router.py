from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from features.auth.dependencies import get_current_user
from features.users.models import User

from .schemas import ActivityFeedResponse, ActivityLogResponse
from .service import get_project_activity

router = APIRouter(tags=["Audit"])


@router.get(
    "/api/v1/projects/{project_id}/activity",
    response_model=ActivityFeedResponse,
)
async def get_activity(
    project_id: UUID,
    session: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    activities = await get_project_activity(session=session, project_id=project_id)
    return ActivityFeedResponse(
        activities=[
            ActivityLogResponse(
                id=a.id,
                project_id=a.project_id,
                entity_id=a.entity_id,
                actor_id=a.actor_id,
                action_type=a.action_type,
                summary=a.summary,
                created_at=a.created_at,
                metadata_payload=a.metadata_payload,
            )
            for a in activities
        ],
        total=len(activities),
    )
