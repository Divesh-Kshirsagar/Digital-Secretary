from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict
from datetime import datetime


class TagBase(BaseModel):
    name: str
    color: Optional[str] = "blue"


class TagCreate(TagBase):
    pass


class TagUpdate(BaseModel):
    name: Optional[str] = None
    color: Optional[str] = None


class TagResponse(TagBase):
    id: uuid.UUID
    project_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EntityTagBase(BaseModel):
    tag_id: uuid.UUID


class EntityTagCreate(EntityTagBase):
    pass


class EntityTagResponse(BaseModel):
    id: uuid.UUID
    entity_id: uuid.UUID
    tag_id: uuid.UUID
    tag: TagResponse
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
