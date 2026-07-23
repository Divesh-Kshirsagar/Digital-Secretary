import uuid
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.schemas import StandardResponse
from features.auth.dependencies import get_current_user
from features.users.models import User
from .repository import OrganizationRepository
from .service import OrganizationService
from .schemas import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationRead,
    OrganizationWithRole,
    MemberRead,
    MemberRoleUpdate,
    InviteCreate,
    InviteRead,
)

router = APIRouter(prefix="/api/v1/organizations", tags=["Organizations"])


# ---------------------------------------------------------------------------
# Dependency: build service
# ---------------------------------------------------------------------------


def get_org_service(session: AsyncSession = Depends(get_db)) -> OrganizationService:
    return OrganizationService(OrganizationRepository(session))


# ---------------------------------------------------------------------------
# Organization CRUD
# ---------------------------------------------------------------------------


@router.post("", response_model=StandardResponse[OrganizationRead], status_code=201)
async def create_organization(
    data: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """Create a new organization. The requesting user becomes the owner."""
    org = await svc.create_organization(data, current_user.id)
    return StandardResponse(data=OrganizationRead.model_validate(org))


@router.get("", response_model=StandardResponse[List[OrganizationWithRole]])
async def list_my_organizations(
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """List all organizations the current user belongs to."""
    org_roles = await svc.get_user_organizations(current_user.id)
    result = [
        OrganizationWithRole(
            **OrganizationRead.model_validate(org).model_dump(), current_user_role=role
        )
        for org, role in org_roles
    ]
    return StandardResponse(data=result)


@router.get("/{org_id}", response_model=StandardResponse[OrganizationRead])
async def get_organization(
    org_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """Get a single organization. User must be a member."""
    await svc.require_membership(org_id, current_user.id)
    org = await svc.get_organization(org_id)
    return StandardResponse(data=OrganizationRead.model_validate(org))


@router.patch("/{org_id}", response_model=StandardResponse[OrganizationRead])
async def update_organization(
    org_id: uuid.UUID,
    data: OrganizationUpdate,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """Update org details. Requires owner or admin role."""
    org = await svc.update_organization(org_id, data, current_user.id)
    return StandardResponse(data=OrganizationRead.model_validate(org))


@router.delete("/{org_id}", response_model=StandardResponse[str])
async def delete_organization(
    org_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """Soft-delete an organization. Requires owner role."""
    await svc.delete_organization(org_id, current_user.id)
    return StandardResponse(data="Organization deleted")


# ---------------------------------------------------------------------------
# Member management
# ---------------------------------------------------------------------------


@router.get("/{org_id}/members", response_model=StandardResponse[List[MemberRead]])
async def list_members(
    org_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """List all members of an organization."""
    await svc.require_membership(org_id, current_user.id)
    members = await svc.get_members(org_id)
    return StandardResponse(data=[MemberRead.model_validate(m) for m in members])


@router.patch(
    "/{org_id}/members/{user_id}/role", response_model=StandardResponse[MemberRead]
)
async def update_member_role(
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    data: MemberRoleUpdate,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """Change a member's role. Requires owner or admin."""
    member = await svc.update_member_role(org_id, user_id, data.role, current_user.id)
    return StandardResponse(data=MemberRead.model_validate(member))


@router.delete("/{org_id}/members/{user_id}", response_model=StandardResponse[str])
async def remove_member(
    org_id: uuid.UUID,
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """Remove a member from the organization. Requires owner or admin."""
    await svc.remove_member(org_id, user_id, current_user.id)
    return StandardResponse(data="Member removed")


# ---------------------------------------------------------------------------
# Invite flow
# ---------------------------------------------------------------------------


@router.post(
    "/{org_id}/members/invite",
    response_model=StandardResponse[InviteRead],
    status_code=201,
)
async def invite_member(
    org_id: uuid.UUID,
    data: InviteCreate,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """Invite a user by email to join the organization."""
    invite = await svc.invite_member(org_id, data, current_user.id)
    return StandardResponse(data=InviteRead.model_validate(invite))


@router.get("/{org_id}/invites", response_model=StandardResponse[List[InviteRead]])
async def list_invites(
    org_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """List all pending invites for an organization."""
    invites = await svc.get_invites(org_id, current_user.id)
    return StandardResponse(data=[InviteRead.model_validate(i) for i in invites])


@router.post("/invites/{token}/accept", response_model=StandardResponse[MemberRead])
async def accept_invite(
    token: str,
    current_user: User = Depends(get_current_user),
    svc: OrganizationService = Depends(get_org_service),
):
    """Accept an organization invitation using the token from the invite email."""
    member = await svc.accept_invite(token, current_user.id, current_user.email)
    return StandardResponse(data=MemberRead.model_validate(member))
