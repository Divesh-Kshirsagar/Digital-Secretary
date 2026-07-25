from uuid import UUID
from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, ConfigDict
from .models import LayoutType


class SavedViewBase(BaseModel):
    name: str
    description: Optional[str] = None
    layout_type: LayoutType = LayoutType.TABLE
    config: dict[str, Any] = {}


class SavedViewCreate(SavedViewBase):
    context_id: Optional[UUID] = None
    is_system: bool = False


class SavedViewUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    layout_type: Optional[LayoutType] = None
    config: Optional[dict[str, Any]] = None
    is_system: Optional[bool] = None


class SavedViewResponse(SavedViewBase):
    id: UUID
    project_id: UUID
    context_id: Optional[UUID] = None
    is_system: bool
    creator_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
