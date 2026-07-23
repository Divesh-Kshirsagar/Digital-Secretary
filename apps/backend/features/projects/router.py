import uuid
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.schemas import StandardResponse
from features.auth.dependencies import get_current_user
from features.users.models import User
from .repository import ProjectRepository
from .service import ProjectService
from .schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectRead,
    ProjectWithRole,
    ProjectPreferencesRead,
    ProjectPreferencesUpdate,
    ProjectSecretaryPreferencesRead,
    ProjectSecretaryPreferencesUpdate,
    ProjectMemberRead,
    ProjectMemberAdd,
    ProjectMemberRoleUpdate,
)

router = APIRouter(tags=["Projects"])


def get_project_service(session: AsyncSession = Depends(get_db)) -> ProjectService:
    return ProjectService(ProjectRepository(session))


# ---------------------------------------------------------------------------
# Org-scoped project routes
# ---------------------------------------------------------------------------


@router.post(
    "/api/v1/organizations/{org_id}/projects",
    response_model=StandardResponse[ProjectRead],
    status_code=201,
)
async def create_project(
    org_id: uuid.UUID,
    data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Create a new project inside an organization."""
    project = await svc.create_project(data, org_id, current_user.id)
    return StandardResponse(data=ProjectRead.model_validate(project))


@router.get(
    "/api/v1/organizations/{org_id}/projects",
    response_model=StandardResponse[List[ProjectWithRole]],
)
async def list_projects(
    org_id: uuid.UUID,
    include_archived: bool = Query(False),
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """List all projects in an org that the current user is a member of."""
    project_roles = await svc.get_user_projects(current_user.id, org_id)
    result = [
        ProjectWithRole(
            **ProjectRead.model_validate(p).model_dump(), current_user_role=role
        )
        for p, role in project_roles
    ]
    return StandardResponse(data=result)


# ---------------------------------------------------------------------------
# Project-level routes
# ---------------------------------------------------------------------------


@router.get(
    "/api/v1/projects/{project_id}",
    response_model=StandardResponse[ProjectWithRole],
)
async def get_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Get a single project. User must be a member."""
    await svc.require_membership(project_id, current_user.id)
    project = await svc.get_project(project_id)
    role = await svc.get_current_user_role(project_id, current_user.id)
    return StandardResponse(
        data=ProjectWithRole(
            **ProjectRead.model_validate(project).model_dump(), current_user_role=role
        )
    )


@router.patch(
    "/api/v1/projects/{project_id}",
    response_model=StandardResponse[ProjectRead],
)
async def update_project(
    project_id: uuid.UUID,
    data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Update project details. Requires owner or manager."""
    project = await svc.update_project(project_id, data, current_user.id)
    return StandardResponse(data=ProjectRead.model_validate(project))


@router.post(
    "/api/v1/projects/{project_id}/archive",
    response_model=StandardResponse[ProjectRead],
)
async def archive_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Archive a project. Requires owner."""
    project = await svc.archive_project(project_id, current_user.id)
    return StandardResponse(data=ProjectRead.model_validate(project))


@router.post(
    "/api/v1/projects/{project_id}/restore",
    response_model=StandardResponse[ProjectRead],
)
async def restore_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Restore an archived project. Requires owner."""
    project = await svc.restore_project(project_id, current_user.id)
    return StandardResponse(data=ProjectRead.model_validate(project))


@router.delete(
    "/api/v1/projects/{project_id}",
    response_model=StandardResponse[str],
)
async def delete_project(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Soft-delete a project. Requires owner."""
    await svc.delete_project(project_id, current_user.id)
    return StandardResponse(data="Project deleted")


# ---------------------------------------------------------------------------
# Preferences
# ---------------------------------------------------------------------------


@router.get(
    "/api/v1/projects/{project_id}/preferences",
    response_model=StandardResponse[ProjectPreferencesRead],
)
async def get_preferences(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Get project preferences."""
    await svc.require_membership(project_id, current_user.id)
    prefs = await svc.get_preferences(project_id)
    return StandardResponse(data=ProjectPreferencesRead.model_validate(prefs))


@router.patch(
    "/api/v1/projects/{project_id}/preferences",
    response_model=StandardResponse[ProjectPreferencesRead],
)
async def update_preferences(
    project_id: uuid.UUID,
    data: ProjectPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Update project preferences. Requires owner or manager."""
    prefs = await svc.update_preferences(project_id, data, current_user.id)
    return StandardResponse(data=ProjectPreferencesRead.model_validate(prefs))


@router.get(
    "/api/v1/projects/{project_id}/secretary-preferences",
    response_model=StandardResponse[ProjectSecretaryPreferencesRead],
)
async def get_secretary_preferences(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Get secretary (AI) preferences for the project."""
    await svc.require_membership(project_id, current_user.id)
    prefs = await svc.get_secretary_preferences(project_id)
    return StandardResponse(data=ProjectSecretaryPreferencesRead.model_validate(prefs))


@router.patch(
    "/api/v1/projects/{project_id}/secretary-preferences",
    response_model=StandardResponse[ProjectSecretaryPreferencesRead],
)
async def update_secretary_preferences(
    project_id: uuid.UUID,
    data: ProjectSecretaryPreferencesUpdate,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Update secretary (AI) preferences. Requires owner or manager."""
    prefs = await svc.update_secretary_preferences(project_id, data, current_user.id)
    return StandardResponse(data=ProjectSecretaryPreferencesRead.model_validate(prefs))


# ---------------------------------------------------------------------------
# Members
# ---------------------------------------------------------------------------


@router.get(
    "/api/v1/projects/{project_id}/members",
    response_model=StandardResponse[List[ProjectMemberRead]],
)
async def list_project_members(
    project_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """List all members of a project."""
    await svc.require_membership(project_id, current_user.id)
    members = await svc.get_members(project_id)
    return StandardResponse(data=[ProjectMemberRead.model_validate(m) for m in members])


@router.post(
    "/api/v1/projects/{project_id}/members",
    response_model=StandardResponse[ProjectMemberRead],
    status_code=201,
)
async def add_project_member(
    project_id: uuid.UUID,
    data: ProjectMemberAdd,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Add a user to a project. Requires owner or manager."""
    member = await svc.add_member(project_id, data, current_user.id)
    return StandardResponse(data=ProjectMemberRead.model_validate(member))


@router.patch(
    "/api/v1/projects/{project_id}/members/{user_id}/role",
    response_model=StandardResponse[ProjectMemberRead],
)
async def update_project_member_role(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    data: ProjectMemberRoleUpdate,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Update a member's project role. Requires owner."""
    member = await svc.update_member_role(
        project_id, user_id, data.role, current_user.id
    )
    return StandardResponse(data=ProjectMemberRead.model_validate(member))


@router.delete(
    "/api/v1/projects/{project_id}/members/{user_id}",
    response_model=StandardResponse[str],
)
async def remove_project_member(
    project_id: uuid.UUID,
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    svc: ProjectService = Depends(get_project_service),
):
    """Remove a member from a project. Requires owner or manager."""
    await svc.remove_member(project_id, user_id, current_user.id)
    return StandardResponse(data="Member removed")
