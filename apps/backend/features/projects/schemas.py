import uuid
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, field_validator
import re

from .models import ProjectStatus, ProjectMemberRole, AIAutonomyLevel


# ---------------------------------------------------------------------------
# Project Schemas
# ---------------------------------------------------------------------------

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Project name cannot be empty")
        return v


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class ProjectRead(BaseModel):
    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    slug: str
    description: Optional[str]
    status: ProjectStatus
    created_by: Optional[uuid.UUID]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectListItem(BaseModel):
    """Lightweight project summary for list views."""
    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    slug: str
    description: Optional[str]
    status: ProjectStatus
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Preferences Schemas
# ---------------------------------------------------------------------------

class ProjectPreferencesRead(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    default_view: str
    default_layout: str
    timezone: str
    working_days: str
    theme: Optional[str]

    model_config = {"from_attributes": True}


class ProjectPreferencesUpdate(BaseModel):
    default_view: Optional[str] = None
    default_layout: Optional[str] = None
    timezone: Optional[str] = None
    working_days: Optional[str] = None
    theme: Optional[str] = None


class ProjectSecretaryPreferencesRead(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    ai_tone: str
    ai_autonomy_level: AIAutonomyLevel
    auto_capture: bool

    model_config = {"from_attributes": True}


class ProjectSecretaryPreferencesUpdate(BaseModel):
    ai_tone: Optional[str] = None
    ai_autonomy_level: Optional[AIAutonomyLevel] = None
    auto_capture: Optional[bool] = None


# ---------------------------------------------------------------------------
# Member Schemas
# ---------------------------------------------------------------------------

class ProjectMemberRead(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    user_id: uuid.UUID
    role: ProjectMemberRole
    created_at: datetime

    model_config = {"from_attributes": True}


class ProjectMemberAdd(BaseModel):
    user_id: uuid.UUID
    role: ProjectMemberRole = ProjectMemberRole.CONTRIBUTOR


class ProjectMemberRoleUpdate(BaseModel):
    role: ProjectMemberRole


# ---------------------------------------------------------------------------
# Enriched: project with current user's role
# ---------------------------------------------------------------------------

class ProjectWithRole(ProjectRead):
    current_user_role: Optional[ProjectMemberRole] = None
