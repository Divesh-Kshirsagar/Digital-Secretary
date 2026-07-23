import uuid
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from .models import (
    Organization,
    OrganizationMember,
    OrganizationInvite,
    OrgMemberRole,
    InviteStatus,
)


class OrganizationRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # -----------------------------------------------------------------------
    # Organization CRUD
    # -----------------------------------------------------------------------

    async def create(
        self,
        name: str,
        slug: str,
        owner_id: uuid.UUID,
        description: Optional[str] = None,
        logo_url: Optional[str] = None,
    ) -> Organization:
        org = Organization(
            name=name,
            slug=slug,
            owner_id=owner_id,
            description=description,
            logo_url=logo_url,
        )
        self.session.add(org)
        await self.session.flush()
        await self.session.refresh(org)
        return org

    async def get_by_id(self, org_id: uuid.UUID) -> Optional[Organization]:
        stmt = select(Organization).where(
            and_(Organization.id == org_id, Organization.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Optional[Organization]:
        stmt = select(Organization).where(
            and_(Organization.slug == slug, Organization.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_owner(self, owner_id: uuid.UUID) -> list[Organization]:
        stmt = select(Organization).where(
            and_(Organization.owner_id == owner_id, Organization.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def update(self, org: Organization, **kwargs) -> Organization:
        for key, value in kwargs.items():
            if value is not None:
                setattr(org, key, value)
        await self.session.flush()
        await self.session.refresh(org)
        return org

    async def soft_delete(
        self, org: Organization, deleted_by: uuid.UUID
    ) -> Organization:
        from datetime import datetime, timezone

        org.is_deleted = True
        org.deleted_at = datetime.now(timezone.utc)
        org.deleted_by = deleted_by
        await self.session.flush()
        return org

    # -----------------------------------------------------------------------
    # Membership
    # -----------------------------------------------------------------------

    async def get_member(
        self, org_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[OrganizationMember]:
        stmt = select(OrganizationMember).where(
            and_(
                OrganizationMember.org_id == org_id,
                OrganizationMember.user_id == user_id,
                OrganizationMember.is_deleted == False,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_members(self, org_id: uuid.UUID) -> list[OrganizationMember]:
        stmt = select(OrganizationMember).where(
            and_(
                OrganizationMember.org_id == org_id,
                OrganizationMember.is_deleted == False,
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add_member(
        self, org_id: uuid.UUID, user_id: uuid.UUID, role: OrgMemberRole
    ) -> OrganizationMember:
        member = OrganizationMember(org_id=org_id, user_id=user_id, role=role)
        self.session.add(member)
        await self.session.flush()
        await self.session.refresh(member)
        return member

    async def update_member_role(
        self, member: OrganizationMember, role: OrgMemberRole
    ) -> OrganizationMember:
        member.role = role
        await self.session.flush()
        return member

    async def remove_member(
        self, member: OrganizationMember, deleted_by: uuid.UUID
    ) -> None:
        from datetime import datetime, timezone

        member.is_deleted = True
        member.deleted_at = datetime.now(timezone.utc)
        member.deleted_by = deleted_by
        await self.session.flush()

    async def get_orgs_for_user(
        self, user_id: uuid.UUID
    ) -> list[tuple[Organization, OrgMemberRole]]:
        """Return all active orgs that a user is a member of, with their role."""
        stmt = (
            select(Organization, OrganizationMember.role)
            .join(OrganizationMember, OrganizationMember.org_id == Organization.id)
            .where(
                and_(
                    OrganizationMember.user_id == user_id,
                    OrganizationMember.is_deleted == False,
                    Organization.is_deleted == False,
                )
            )
        )
        result = await self.session.execute(stmt)
        return [(row[0], row[1]) for row in result.all()]

    # -----------------------------------------------------------------------
    # Invites
    # -----------------------------------------------------------------------

    async def create_invite(
        self,
        org_id: uuid.UUID,
        email: str,
        role: OrgMemberRole,
        invited_by: uuid.UUID,
        token: str,
    ) -> OrganizationInvite:
        invite = OrganizationInvite(
            org_id=org_id, email=email, role=role, invited_by=invited_by, token=token
        )
        self.session.add(invite)
        await self.session.flush()
        await self.session.refresh(invite)
        return invite

    async def get_invite_by_token(self, token: str) -> Optional[OrganizationInvite]:
        stmt = select(OrganizationInvite).where(
            and_(
                OrganizationInvite.token == token,
                OrganizationInvite.is_deleted == False,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_pending_invite(
        self, org_id: uuid.UUID, email: str
    ) -> Optional[OrganizationInvite]:
        stmt = select(OrganizationInvite).where(
            and_(
                OrganizationInvite.org_id == org_id,
                OrganizationInvite.email == email,
                OrganizationInvite.status == InviteStatus.PENDING,
                OrganizationInvite.is_deleted == False,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_invites(self, org_id: uuid.UUID) -> list[OrganizationInvite]:
        stmt = select(OrganizationInvite).where(
            and_(
                OrganizationInvite.org_id == org_id,
                OrganizationInvite.is_deleted == False,
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def accept_invite(self, invite: OrganizationInvite) -> OrganizationInvite:
        invite.status = InviteStatus.ACCEPTED
        await self.session.flush()
        return invite
