import uuid
from typing import Optional, Any
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from .models import EntityType, EntityStatus, EntityPriority, AssignmentRole


class EntityBase(BaseModel):
    title: str = Field(..., max_length=255)
    type: EntityType
    status: EntityStatus = EntityStatus.DRAFT
    priority: EntityPriority = EntityPriority.NONE
    context_id: Optional[uuid.UUID] = None


class EntityCreate(EntityBase):
    pass


class EntityUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=255)
    status: Optional[EntityStatus] = None
    priority: Optional[EntityPriority] = None
    context_id: Optional[uuid.UUID] = None


class EntityDocumentUpdate(BaseModel):
    content: Optional[str] = None


class EntityAssignmentCreate(BaseModel):
    user_id: uuid.UUID
    role: AssignmentRole


class EntityAssignmentResponse(BaseModel):
    id: uuid.UUID
    entity_id: uuid.UUID
    user_id: uuid.UUID
    role: AssignmentRole
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EntityScheduleResponse(BaseModel):
    id: uuid.UUID
    entity_id: uuid.UUID
    start_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class EntityMetadataResponse(BaseModel):
    id: uuid.UUID
    entity_id: uuid.UUID
    data: dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class EntityResponse(EntityBase):
    id: uuid.UUID
    project_id: uuid.UUID
    creator_id: Optional[uuid.UUID]
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EntityDocumentResponse(BaseModel):
    id: uuid.UUID
    entity_id: uuid.UUID
    content: Optional[str] = None
    format: str

    model_config = ConfigDict(from_attributes=True)


class EntityDetailResponse(EntityResponse):
    document: Optional[EntityDocumentResponse] = None
    schedule: Optional[EntityScheduleResponse] = None
    metadata_store: Optional[EntityMetadataResponse] = None
    assignments: list[EntityAssignmentResponse] = []

    model_config = ConfigDict(from_attributes=True)


from enum import Enum


class FilterOperator(str, Enum):
    EQ = "eq"
    NEQ = "neq"
    IN = "in"
    NIN = "nin"
    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"
    CONTAINS = "contains"
    NOT_CONTAINS = "not_contains"


class LogicalOperator(str, Enum):
    AND = "AND"
    OR = "OR"


class FilterCondition(BaseModel):
    field: str
    operator: FilterOperator
    value: Any


class SortDirection(str, Enum):
    ASC = "asc"
    DESC = "desc"


class SortCondition(BaseModel):
    field: str
    direction: SortDirection = SortDirection.DESC


class QueryRequest(BaseModel):
    filters: list[FilterCondition] = []
    logical_operator: LogicalOperator = LogicalOperator.AND
    sort: list[SortCondition] = []
    search: Optional[str] = None
    cursor: Optional[uuid.UUID] = None
    limit: int = Field(50, ge=1, le=100)
