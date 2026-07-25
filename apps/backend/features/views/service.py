from uuid import UUID
from typing import Sequence
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from .repository import ViewRepository
from .schemas import SavedViewCreate, SavedViewUpdate
from .models import SavedView
from features.projects.service import ProjectService
from features.projects.models import ProjectMemberRole


class ViewService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = ViewRepository(session)
        self.project_service = ProjectService(session)

    async def _verify_project_access(self, project_id: UUID, user_id: UUID) -> None:
        """Verify user has access to the project."""
        member = await self.project_service.get_member(project_id, user_id)
        if not member:
            raise HTTPException(status_code=403, detail="Not a member of this project")
        return member

    async def get_views(
        self, project_id: UUID, user_id: UUID, context_id: UUID | None = None
    ) -> Sequence[SavedView]:
        await self._verify_project_access(project_id, user_id)
        return await self.repository.get_multi(
            project_id=project_id, context_id=context_id
        )

    async def get_view(
        self, project_id: UUID, view_id: UUID, user_id: UUID
    ) -> SavedView:
        await self._verify_project_access(project_id, user_id)
        view = await self.repository.get(view_id)
        if not view or view.project_id != project_id:
            raise HTTPException(status_code=404, detail="View not found")
        return view

    async def create_view(
        self, project_id: UUID, user_id: UUID, view_in: SavedViewCreate
    ) -> SavedView:
        member = await self._verify_project_access(project_id, user_id)

        # Only admins/owners can create system views
        if view_in.is_system and member.role not in [
            ProjectMemberRole.OWNER,
            ProjectMemberRole.ADMIN,
        ]:
            raise HTTPException(
                status_code=403, detail="Only admins can create system views"
            )

        view = await self.repository.create(
            project_id=project_id, creator_id=user_id, obj_in=view_in
        )
        await self.session.commit()
        return view

    async def update_view(
        self, project_id: UUID, view_id: UUID, user_id: UUID, view_in: SavedViewUpdate
    ) -> SavedView:
        member = await self._verify_project_access(project_id, user_id)
        view = await self.get_view(project_id, view_id, user_id)

        # System views can only be modified by admins/owners
        if view.is_system and member.role not in [
            ProjectMemberRole.OWNER,
            ProjectMemberRole.ADMIN,
        ]:
            raise HTTPException(
                status_code=403, detail="Only admins can modify system views"
            )

        view = await self.repository.update(db_obj=view, obj_in=view_in)
        await self.session.commit()
        return view

    async def delete_view(self, project_id: UUID, view_id: UUID, user_id: UUID) -> None:
        member = await self._verify_project_access(project_id, user_id)
        view = await self.get_view(project_id, view_id, user_id)

        # System views can only be deleted by admins/owners
        if view.is_system and member.role not in [
            ProjectMemberRole.OWNER,
            ProjectMemberRole.ADMIN,
        ]:
            raise HTTPException(
                status_code=403, detail="Only admins can delete system views"
            )

        await self.repository.delete(db_obj=view)
        await self.session.commit()
