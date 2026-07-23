import uuid
import secrets
import re
from typing import Optional
from fastapi import HTTPException, status

from .repository import OrganizationRepository
from .models import Organization, OrganizationMember, OrganizationInvite, OrgMemberRole
from .schemas import OrganizationCreate, OrganizationUpdate, InviteCreate


def _slugify(name: str) -> str:
    """Convert an org name to a URL-safe slug."""
    slug = name.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"[\s_-]+", "-", slug)
    slug = slug.strip("-")
    return slug


class OrganizationService:
    def __init__(self, repo: OrganizationRepository):
        self.repo = repo

    # -----------------------------------------------------------------------
    # Organization operations
    # -----------------------------------------------------------------------

    async def create_organization(
        self, data: OrganizationCreate, owner_id: uuid.UUID
    ) -> Organization:
        base_slug = _slugify(data.name)
        # Ensure slug uniqueness by appending random suffix if taken
        slug = base_slug
        existing = await self.repo.get_by_slug(slug)
        if existing:
            slug = f"{base_slug}-{secrets.token_hex(3)}"

        org = await self.repo.create(
            name=data.name,
            slug=slug,
            owner_id=owner_id,
            description=data.description,
            logo_url=data.logo_url,
        )
        # Owner automatically becomes a member with OWNER role
        await self.repo.add_member(org.id, owner_id, OrgMemberRole.OWNER)
        return org

    async def get_organization(self, org_id: uuid.UUID) -> Organization:
        org = await self.repo.get_by_id(org_id)
        if not org:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
            )
        return org

    async def get_user_organizations(
        self, user_id: uuid.UUID
    ) -> list[tuple[Organization, OrgMemberRole]]:
        return await self.repo.get_orgs_for_user(user_id)

    async def update_organization(
        self, org_id: uuid.UUID, data: OrganizationUpdate, requesting_user_id: uuid.UUID
    ) -> Organization:
        org = await self.get_organization(org_id)
        await self._require_role(
            org_id, requesting_user_id, [OrgMemberRole.OWNER, OrgMemberRole.ADMIN]
        )
        return await self.repo.update(
            org, name=data.name, description=data.description, logo_url=data.logo_url
        )

    async def delete_organization(
        self, org_id: uuid.UUID, requesting_user_id: uuid.UUID
    ) -> None:
        org = await self.get_organization(org_id)
        await self._require_role(org_id, requesting_user_id, [OrgMemberRole.OWNER])
        await self.repo.soft_delete(org, requesting_user_id)

    # -----------------------------------------------------------------------
    # Member operations
    # -----------------------------------------------------------------------

    async def get_members(self, org_id: uuid.UUID) -> list[OrganizationMember]:
        await self.get_organization(org_id)  # ensures org exists
        return await self.repo.get_members(org_id)

    async def update_member_role(
        self,
        org_id: uuid.UUID,
        target_user_id: uuid.UUID,
        new_role: OrgMemberRole,
        requesting_user_id: uuid.UUID,
    ) -> OrganizationMember:
        await self._require_role(
            org_id, requesting_user_id, [OrgMemberRole.OWNER, OrgMemberRole.ADMIN]
        )
        # Can't change the owner's role
        org = await self.get_organization(org_id)
        if str(target_user_id) == str(org.owner_id) and new_role != OrgMemberRole.OWNER:
            raise HTTPException(
                status_code=400, detail="Cannot change the organization owner's role"
            )
        member = await self.repo.get_member(org_id, target_user_id)
        if not member:
            raise HTTPException(status_code=404, detail="Member not found")
        return await self.repo.update_member_role(member, new_role)

    async def remove_member(
        self,
        org_id: uuid.UUID,
        target_user_id: uuid.UUID,
        requesting_user_id: uuid.UUID,
    ) -> None:
        await self._require_role(
            org_id, requesting_user_id, [OrgMemberRole.OWNER, OrgMemberRole.ADMIN]
        )
        # Can't remove owner
        org = await self.get_organization(org_id)
        if str(target_user_id) == str(org.owner_id):
            raise HTTPException(
                status_code=400, detail="Cannot remove the organization owner"
            )
        member = await self.repo.get_member(org_id, target_user_id)
        if not member:
            raise HTTPException(status_code=404, detail="Member not found")
        await self.repo.remove_member(member, requesting_user_id)

    # -----------------------------------------------------------------------
    # Invite operations
    # -----------------------------------------------------------------------

    async def invite_member(
        self, org_id: uuid.UUID, data: InviteCreate, requesting_user_id: uuid.UUID
    ) -> OrganizationInvite:
        await self._require_role(
            org_id, requesting_user_id, [OrgMemberRole.OWNER, OrgMemberRole.ADMIN]
        )

        # Check if user is already a member
        existing_member = await self.repo.get_member(
            org_id, uuid.UUID(int=0)
        )  # placeholder
        # Check if already pending invite
        existing_invite = await self.repo.get_pending_invite(org_id, data.email)
        if existing_invite:
            raise HTTPException(
                status_code=400,
                detail="An invitation is already pending for this email",
            )

        token = secrets.token_urlsafe(32)
        invite = await self.repo.create_invite(
            org_id=org_id,
            email=data.email,
            role=data.role,
            invited_by=requesting_user_id,
            token=token,
        )
        return invite

    async def accept_invite(
        self, token: str, accepting_user_id: uuid.UUID, accepting_email: str
    ) -> OrganizationMember:
        invite = await self.repo.get_invite_by_token(token)
        if not invite:
            raise HTTPException(
                status_code=404, detail="Invitation not found or expired"
            )
        if invite.email.lower() != accepting_email.lower():
            raise HTTPException(
                status_code=403,
                detail="This invitation is for a different email address",
            )
        from .models import InviteStatus

        if invite.status != InviteStatus.PENDING:
            raise HTTPException(
                status_code=400, detail=f"Invitation is already {invite.status.value}"
            )

        # Check already a member
        existing = await self.repo.get_member(invite.org_id, accepting_user_id)
        if existing:
            raise HTTPException(
                status_code=400, detail="You are already a member of this organization"
            )

        await self.repo.accept_invite(invite)
        member = await self.repo.add_member(
            invite.org_id, accepting_user_id, invite.role
        )
        return member

    async def get_invites(
        self, org_id: uuid.UUID, requesting_user_id: uuid.UUID
    ) -> list[OrganizationInvite]:
        await self._require_role(
            org_id, requesting_user_id, [OrgMemberRole.OWNER, OrgMemberRole.ADMIN]
        )
        return await self.repo.get_invites(org_id)

    # -----------------------------------------------------------------------
    # Permission helpers
    # -----------------------------------------------------------------------

    async def _require_role(
        self, org_id: uuid.UUID, user_id: uuid.UUID, allowed_roles: list[OrgMemberRole]
    ) -> OrganizationMember:
        member = await self.repo.get_member(org_id, user_id)
        if not member or member.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )
        return member

    async def get_current_user_role(
        self, org_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[OrgMemberRole]:
        member = await self.repo.get_member(org_id, user_id)
        return member.role if member else None

    async def require_membership(
        self, org_id: uuid.UUID, user_id: uuid.UUID
    ) -> OrganizationMember:
        member = await self.repo.get_member(org_id, user_id)
        if not member:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not a member of this organization",
            )
        return member
