from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from uuid import UUID


class ContextBase(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str] = None
    color: Optional[str] = Field(None, max_length=64)
    icon: Optional[str] = Field(None, max_length=64)
    parent_id: Optional[UUID] = None


class ContextCreate(ContextBase):
    pass


class ContextUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    color: Optional[str] = Field(None, max_length=64)
    icon: Optional[str] = Field(None, max_length=64)
    parent_id: Optional[UUID] = None


class ContextResponse(ContextBase):
    id: UUID
    project_id: UUID
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ContextTreeResponse(ContextResponse):
    children: list["ContextTreeResponse"] = []


ContextTreeResponse.model_rebuild()
