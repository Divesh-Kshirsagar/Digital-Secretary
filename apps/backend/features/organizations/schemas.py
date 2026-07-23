import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, field_validator
import re

from .models import OrgMemberRole, InviteStatus


# ---------------------------------------------------------------------------
# Organization Schemas
# ---------------------------------------------------------------------------


class OrganizationCreate(BaseModel):
    name: str
    description: Optional[str] = None
    logo_url: Optional[str] = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Organization name cannot be empty")
        return v


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    logo_url: Optional[str] = None


class OrganizationRead(BaseModel):
    id: uuid.UUID
    name: str
    slug: str
    description: Optional[str]
    logo_url: Optional[str]
    owner_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Member Schemas
# ---------------------------------------------------------------------------


class MemberRead(BaseModel):
    id: uuid.UUID
    org_id: uuid.UUID
    user_id: uuid.UUID
    role: OrgMemberRole
    created_at: datetime

    model_config = {"from_attributes": True}


class MemberRoleUpdate(BaseModel):
    role: OrgMemberRole


# ---------------------------------------------------------------------------
# Invite Schemas
# ---------------------------------------------------------------------------


class InviteCreate(BaseModel):
    email: str
    role: OrgMemberRole = OrgMemberRole.MEMBER

    @field_validator("email")
    @classmethod
    def valid_email(cls, v: str) -> str:
        v = v.strip().lower()
        if not re.match(r"[^@]+@[^@]+\.[^@]+", v):
            raise ValueError("Invalid email address")
        return v


class InviteRead(BaseModel):
    id: uuid.UUID
    org_id: uuid.UUID
    email: str
    role: OrgMemberRole
    status: InviteStatus
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Enriched org with current user's membership role
# ---------------------------------------------------------------------------


class OrganizationWithRole(OrganizationRead):
    current_user_role: OrgMemberRole
