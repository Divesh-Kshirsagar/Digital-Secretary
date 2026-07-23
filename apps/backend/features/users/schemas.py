from pydantic import BaseModel, ConfigDict
import uuid
from datetime import datetime
from typing import Optional
from .models import UserStatus


class UserPreferenceRead(BaseModel):
    id: uuid.UUID
    theme: str
    language: str
    timezone: str
    date_format: str
    time_format: str
    start_week_on: str
    model_config = ConfigDict(from_attributes=True)


class UserRead(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    avatar_url: Optional[str] = None
    status: UserStatus
    default_organization_id: Optional[uuid.UUID] = None
    onboarding_completed: bool
    onboarding_step: Optional[str] = None
    preference: Optional[UserPreferenceRead] = None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
