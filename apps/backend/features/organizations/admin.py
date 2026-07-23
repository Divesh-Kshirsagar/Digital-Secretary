from sqladmin import ModelView, action
from starlette.requests import Request
from starlette.responses import RedirectResponse
from sqlalchemy import select, and_
from core.database import AsyncSessionLocal
from .models import Organization, OrganizationMember, OrganizationInvite, InviteStatus
from features.users.models import User


class OrganizationAdmin(ModelView, model=Organization):
    name = "Organization"
    name_plural = "Organizations"
    icon = "fa-solid fa-building"
    column_list = ["id", "name", "slug", "owner_id", "is_deleted", "created_at"]
    column_searchable_list = ["name", "slug"]
    column_sortable_list = ["name", "created_at"]
    can_create = True
    can_edit = True
    can_delete = False  # Soft delete only


class OrganizationMemberAdmin(ModelView, model=OrganizationMember):
    name = "Organization Member"
    name_plural = "Organization Members"
    icon = "fa-solid fa-users"
    column_list = ["id", "org_id", "user_id", "role", "is_deleted", "created_at"]
    column_sortable_list = ["role", "created_at"]
    can_create = True
    can_edit = True
    can_delete = False


class OrganizationInviteAdmin(ModelView, model=OrganizationInvite):
    name = "Organization Invite"
    name_plural = "Organization Invites"
    icon = "fa-solid fa-envelope"
    column_list = [
        "id",
        "org_id",
        "email",
        "role",
        "status",
        "expires_at",
        "created_at",
    ]
    column_searchable_list = ["email"]
    can_create = False
    # Prevent direct status edits — use the "Repair Accept" action instead
    can_edit = False
    can_delete = False

    @action(
        name="repair_accept",
        label="Repair Accept → Add Member",
        confirmation_message=(
            "This will mark the invite as ACCEPTED and insert the missing "
            "organization_members row for the invited user. "
            "Only run this if you manually changed status in the DB without going "
            "through the API. Continue?"
        ),
        add_in_detail=True,
        add_in_list=True,
    )
    async def repair_accept_action(
        self, request: Request, pks: list
    ) -> RedirectResponse:
        """
        Safe admin repair for invites whose status was manually set to ACCEPTED
        without the service layer running. Finds the user by email and inserts
        the OrganizationMember row if it doesn't already exist.
        """
        async with AsyncSessionLocal() as session:
            for pk in pks:
                invite_stmt = select(OrganizationInvite).where(
                    OrganizationInvite.id == pk
                )
                result = await session.execute(invite_stmt)
                invite = result.scalar_one_or_none()
                if not invite:
                    continue

                # Mark as accepted regardless of current status
                invite.status = InviteStatus.ACCEPTED

                # Find user by email
                user_stmt = select(User).where(User.email == invite.email)
                user_result = await session.execute(user_stmt)
                user = user_result.scalar_one_or_none()
                if not user:
                    # No user account yet — just mark accepted and move on
                    continue

                # Idempotent member insert
                existing_stmt = select(OrganizationMember).where(
                    and_(
                        OrganizationMember.org_id == invite.org_id,
                        OrganizationMember.user_id == user.id,
                        OrganizationMember.is_deleted == False,
                    )
                )
                existing_result = await session.execute(existing_stmt)
                if existing_result.scalar_one_or_none():
                    continue  # Already a member, nothing to do

                member = OrganizationMember(
                    org_id=invite.org_id,
                    user_id=user.id,
                    role=invite.role,
                )
                session.add(member)

            await session.commit()

        referer = request.headers.get(
            "Referer", request.url_for("admin:list", identity="organizationinvite")
        )
        return RedirectResponse(referer, status_code=302)
