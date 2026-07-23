import uuid
import secrets
import re
from typing import Optional
from fastapi import HTTPException, status

from .repository import ProjectRepository
from .models import (
    Project,
    ProjectPreferences,
    ProjectSecretaryPreferences,
    ProjectMember,
    ProjectStatus,
    ProjectMemberRole,
)
from .schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectPreferencesUpdate,
    ProjectSecretaryPreferencesUpdate,
    ProjectMemberAdd,
)


def _slugify(name: str) -> str:
    slug = name.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"[\s_-]+", "-", slug)
    return slug.strip("-")


class ProjectService:
    def __init__(self, repo: ProjectRepository):
        self.repo = repo

    # -----------------------------------------------------------------------
    # Core project operations
    # -----------------------------------------------------------------------

    async def create_project(
        self, data: ProjectCreate, org_id: uuid.UUID, created_by: uuid.UUID
    ) -> Project:
        base_slug = _slugify(data.name)
        slug = base_slug
        existing = await self.repo.get_by_slug(org_id, slug)
        if existing:
            slug = f"{base_slug}-{secrets.token_hex(3)}"

        project = await self.repo.create(
            org_id=org_id,
            name=data.name,
            slug=slug,
            created_by=created_by,
            description=data.description,
        )
        # Seed default preferences
        await self.repo.create_preferences(project.id)
        await self.repo.create_secretary_preferences(project.id)
        # Creator becomes owner
        await self.repo.add_member(project.id, created_by, ProjectMemberRole.OWNER)
        return project

    async def get_project(self, project_id: uuid.UUID) -> Project:
        project = await self.repo.get_by_id(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Project not found"
            )
        return project

    async def list_org_projects(
        self, org_id: uuid.UUID, include_archived: bool = False
    ) -> list[Project]:
        return await self.repo.list_by_org(org_id, include_archived=include_archived)

    async def get_user_projects(
        self, user_id: uuid.UUID, org_id: uuid.UUID
    ) -> list[tuple[Project, ProjectMemberRole]]:
        return await self.repo.get_projects_for_user(user_id, org_id)

    async def update_project(
        self, project_id: uuid.UUID, data: ProjectUpdate, requesting_user_id: uuid.UUID
    ) -> Project:
        project = await self.get_project(project_id)
        await self._require_manager(project_id, requesting_user_id)
        return await self.repo.update(
            project, name=data.name, description=data.description
        )

    async def archive_project(
        self, project_id: uuid.UUID, requesting_user_id: uuid.UUID
    ) -> Project:
        await self._require_owner(project_id, requesting_user_id)
        project = await self.get_project(project_id)
        return await self.repo.set_status(project, ProjectStatus.ARCHIVED)

    async def restore_project(
        self, project_id: uuid.UUID, requesting_user_id: uuid.UUID
    ) -> Project:
        project = await self.repo.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        await self._require_owner(project_id, requesting_user_id)
        return await self.repo.set_status(project, ProjectStatus.ACTIVE)

    async def delete_project(
        self, project_id: uuid.UUID, requesting_user_id: uuid.UUID
    ) -> None:
        await self._require_owner(project_id, requesting_user_id)
        project = await self.get_project(project_id)
        await self.repo.soft_delete(project, requesting_user_id)

    # -----------------------------------------------------------------------
    # Preferences
    # -----------------------------------------------------------------------

    async def get_preferences(self, project_id: uuid.UUID) -> ProjectPreferences:
        prefs = await self.repo.get_preferences(project_id)
        if not prefs:
            prefs = await self.repo.create_preferences(project_id)
        return prefs

    async def update_preferences(
        self,
        project_id: uuid.UUID,
        data: ProjectPreferencesUpdate,
        requesting_user_id: uuid.UUID,
    ) -> ProjectPreferences:
        await self._require_manager(project_id, requesting_user_id)
        prefs = await self.get_preferences(project_id)
        return await self.repo.update_preferences(
            prefs,
            default_view=data.default_view,
            default_layout=data.default_layout,
            timezone=data.timezone,
            working_days=data.working_days,
            theme=data.theme,
        )

    async def get_secretary_preferences(
        self, project_id: uuid.UUID
    ) -> ProjectSecretaryPreferences:
        prefs = await self.repo.get_secretary_preferences(project_id)
        if not prefs:
            prefs = await self.repo.create_secretary_preferences(project_id)
        return prefs

    async def update_secretary_preferences(
        self,
        project_id: uuid.UUID,
        data: ProjectSecretaryPreferencesUpdate,
        requesting_user_id: uuid.UUID,
    ) -> ProjectSecretaryPreferences:
        await self._require_manager(project_id, requesting_user_id)
        prefs = await self.get_secretary_preferences(project_id)
        return await self.repo.update_secretary_preferences(
            prefs,
            ai_tone=data.ai_tone,
            ai_autonomy_level=data.ai_autonomy_level,
            auto_capture=data.auto_capture,
        )

    # -----------------------------------------------------------------------
    # Member management
    # -----------------------------------------------------------------------

    async def get_members(self, project_id: uuid.UUID) -> list[ProjectMember]:
        await self.get_project(project_id)
        return await self.repo.get_members(project_id)

    async def add_member(
        self,
        project_id: uuid.UUID,
        data: ProjectMemberAdd,
        requesting_user_id: uuid.UUID,
    ) -> ProjectMember:
        await self._require_manager(project_id, requesting_user_id)
        existing = await self.repo.get_member(project_id, data.user_id)
        if existing:
            raise HTTPException(
                status_code=400, detail="User is already a project member"
            )
        return await self.repo.add_member(project_id, data.user_id, data.role)

    async def update_member_role(
        self,
        project_id: uuid.UUID,
        target_user_id: uuid.UUID,
        new_role: ProjectMemberRole,
        requesting_user_id: uuid.UUID,
    ) -> ProjectMember:
        await self._require_owner(project_id, requesting_user_id)
        member = await self.repo.get_member(project_id, target_user_id)
        if not member:
            raise HTTPException(status_code=404, detail="Member not found")
        return await self.repo.update_member_role(member, new_role)

    async def remove_member(
        self,
        project_id: uuid.UUID,
        target_user_id: uuid.UUID,
        requesting_user_id: uuid.UUID,
    ) -> None:
        await self._require_manager(project_id, requesting_user_id)
        member = await self.repo.get_member(project_id, target_user_id)
        if not member:
            raise HTTPException(status_code=404, detail="Member not found")
        if member.role == ProjectMemberRole.OWNER:
            raise HTTPException(
                status_code=400, detail="Cannot remove the project owner"
            )
        await self.repo.remove_member(member, requesting_user_id)

    # -----------------------------------------------------------------------
    # Permission helpers
    # -----------------------------------------------------------------------

    async def require_membership(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> ProjectMember:
        member = await self.repo.get_member(project_id, user_id)
        if not member:
            raise HTTPException(status_code=403, detail="Not a member of this project")
        return member

    async def get_current_user_role(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[ProjectMemberRole]:
        member = await self.repo.get_member(project_id, user_id)
        return member.role if member else None

    async def _require_manager(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> ProjectMember:
        member = await self.repo.get_member(project_id, user_id)
        if not member or member.role not in [
            ProjectMemberRole.OWNER,
            ProjectMemberRole.MANAGER,
        ]:
            raise HTTPException(
                status_code=403, detail="You must be a project owner or manager"
            )
        return member

    async def _require_owner(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> ProjectMember:
        member = await self.repo.get_member(project_id, user_id)
        if not member or member.role != ProjectMemberRole.OWNER:
            raise HTTPException(status_code=403, detail="You must be the project owner")
        return member
