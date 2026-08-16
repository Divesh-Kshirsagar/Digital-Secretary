from uuid import UUID
from datetime import datetime
from pydantic import BaseModel
from typing import List, Optional


class ActivityLogResponse(BaseModel):
    id: UUID
    project_id: UUID
    entity_id: Optional[UUID]
    actor_id: Optional[UUID]
    action_type: str
    summary: str
    created_at: datetime
    metadata_payload: dict


class ActivityFeedResponse(BaseModel):
    activities: List[ActivityLogResponse]
    total: int
