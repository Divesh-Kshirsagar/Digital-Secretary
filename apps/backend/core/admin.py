import uuid
from sqladmin import Admin
from sqladmin.authentication import AuthenticationBackend
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncEngine

from core.database import AsyncSessionLocal
from core.config import settings
from features.auth import repository as auth_repo, passwords


class AdminAuth(AuthenticationBackend):
    async def login(self, request: Request) -> bool:
        form = await request.form()
        email, password = form.get("username"), form.get("password")

        if not email or not password:
            return False

        async with AsyncSessionLocal() as db:
            identity = await auth_repo.get_auth_identity(db, "password", email)
            if not identity or not identity.password_hash:
                return False

            if not passwords.verify_password(password, identity.password_hash):
                return False

            user = await db.get(auth_repo.User, identity.user_id)
            if not user or not user.is_superuser:
                return False

            # Set session token
            request.session.update({"admin_token": str(user.id)})
            return True

    async def logout(self, request: Request) -> bool:
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        token = request.session.get("admin_token")
        if not token:
            return False

        try:
            user_id = uuid.UUID(token)
        except Exception:
            return False

        async with AsyncSessionLocal() as db:
            user = await db.get(auth_repo.User, user_id)
            if not user or not user.is_superuser:
                return False

            return True


def setup_admin(app, engine: AsyncEngine):
    # Secret key should ideally come from settings for production
    authentication_backend = AdminAuth(secret_key=settings.SECRET_KEY or "super-secret")
    admin = Admin(app=app, engine=engine, authentication_backend=authentication_backend)

    # Import and register views dynamically or statically
    from features.users.admin import UserAdmin, UserPreferenceAdmin
    from features.billing.admin import (
        PlanAdmin,
        FeatureAdmin,
        PlanFeatureAdmin,
        CustomerAdmin,
        SubscriptionAdmin,
        UpgradeRequestAdmin,
    )
    from features.organizations.admin import (
        OrganizationAdmin,
        OrganizationMemberAdmin,
        OrganizationInviteAdmin,
    )
    from features.contexts.admin import ContextAdmin
    from features.entities.admin import (
        EntityAdmin,
        EntityDocumentAdmin,
        EntityAssignmentAdmin,
        EntityScheduleAdmin,
        EntityMetadataAdmin,
    )
    from features.projects.admin import (
        ProjectAdmin,
        ProjectPreferencesAdmin,
        ProjectSecretaryPreferencesAdmin,
        ProjectMemberAdmin,
    )

    admin.add_view(UserAdmin)
    admin.add_view(UserPreferenceAdmin)

    admin.add_view(PlanAdmin)
    admin.add_view(FeatureAdmin)
    admin.add_view(PlanFeatureAdmin)
    admin.add_view(CustomerAdmin)
    admin.add_view(SubscriptionAdmin)
    admin.add_view(UpgradeRequestAdmin)

    admin.add_view(OrganizationAdmin)
    admin.add_view(OrganizationMemberAdmin)
    admin.add_view(OrganizationInviteAdmin)

    admin.add_view(ProjectAdmin)
    admin.add_view(ProjectPreferencesAdmin)
    admin.add_view(ProjectSecretaryPreferencesAdmin)
    admin.add_view(ProjectMemberAdmin)

    admin.add_view(ContextAdmin)

    admin.add_view(EntityAdmin)
    admin.add_view(EntityDocumentAdmin)
    admin.add_view(EntityAssignmentAdmin)
    admin.add_view(EntityScheduleAdmin)
    admin.add_view(EntityMetadataAdmin)

    return admin
