import uuid
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from .models import (
    Project,
    ProjectPreferences,
    ProjectSecretaryPreferences,
    ProjectMember,
    ProjectStatus,
    ProjectMemberRole,
)


class ProjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # -----------------------------------------------------------------------
    # Project CRUD
    # -----------------------------------------------------------------------

    async def create(
        self,
        org_id: uuid.UUID,
        name: str,
        slug: str,
        created_by: uuid.UUID,
        description: Optional[str] = None,
    ) -> Project:
        project = Project(
            org_id=org_id,
            name=name,
            slug=slug,
            created_by=created_by,
            description=description,
        )
        self.session.add(project)
        await self.session.flush()
        await self.session.refresh(project)
        return project

    async def get_by_id(self, project_id: uuid.UUID) -> Optional[Project]:
        stmt = select(Project).where(
            and_(Project.id == project_id, Project.is_deleted == False)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug(self, org_id: uuid.UUID, slug: str) -> Optional[Project]:
        stmt = select(Project).where(
            and_(
                Project.org_id == org_id,
                Project.slug == slug,
                Project.is_deleted == False,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def list_by_org(
        self, org_id: uuid.UUID, include_archived: bool = False
    ) -> list[Project]:
        conditions = [Project.org_id == org_id, Project.is_deleted == False]
        if not include_archived:
            conditions.append(Project.status != ProjectStatus.ARCHIVED)
        stmt = (
            select(Project).where(and_(*conditions)).order_by(Project.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def update(self, project: Project, **kwargs) -> Project:
        for key, value in kwargs.items():
            if value is not None:
                setattr(project, key, value)
        await self.session.flush()
        await self.session.refresh(project)
        return project

    async def set_status(self, project: Project, status: ProjectStatus) -> Project:
        project.status = status
        await self.session.flush()
        return project

    async def soft_delete(self, project: Project, deleted_by: uuid.UUID) -> Project:
        project.is_deleted = True
        project.deleted_at = datetime.now(timezone.utc)
        project.deleted_by = deleted_by
        project.status = ProjectStatus.DELETED
        await self.session.flush()
        return project

    # -----------------------------------------------------------------------
    # Preferences
    # -----------------------------------------------------------------------

    async def get_preferences(
        self, project_id: uuid.UUID
    ) -> Optional[ProjectPreferences]:
        stmt = select(ProjectPreferences).where(
            ProjectPreferences.project_id == project_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_preferences(self, project_id: uuid.UUID) -> ProjectPreferences:
        prefs = ProjectPreferences(project_id=project_id)
        self.session.add(prefs)
        await self.session.flush()
        await self.session.refresh(prefs)
        return prefs

    async def update_preferences(
        self, prefs: ProjectPreferences, **kwargs
    ) -> ProjectPreferences:
        for key, value in kwargs.items():
            if value is not None:
                setattr(prefs, key, value)
        await self.session.flush()
        return prefs

    async def get_secretary_preferences(
        self, project_id: uuid.UUID
    ) -> Optional[ProjectSecretaryPreferences]:
        stmt = select(ProjectSecretaryPreferences).where(
            ProjectSecretaryPreferences.project_id == project_id
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create_secretary_preferences(
        self, project_id: uuid.UUID
    ) -> ProjectSecretaryPreferences:
        prefs = ProjectSecretaryPreferences(project_id=project_id)
        self.session.add(prefs)
        await self.session.flush()
        await self.session.refresh(prefs)
        return prefs

    async def update_secretary_preferences(
        self, prefs: ProjectSecretaryPreferences, **kwargs
    ) -> ProjectSecretaryPreferences:
        for key, value in kwargs.items():
            if value is not None:
                setattr(prefs, key, value)
        await self.session.flush()
        return prefs

    # -----------------------------------------------------------------------
    # Members
    # -----------------------------------------------------------------------

    async def get_member(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[ProjectMember]:
        stmt = select(ProjectMember).where(
            and_(
                ProjectMember.project_id == project_id,
                ProjectMember.user_id == user_id,
                ProjectMember.is_deleted == False,
            )
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_members(self, project_id: uuid.UUID) -> list[ProjectMember]:
        stmt = select(ProjectMember).where(
            and_(
                ProjectMember.project_id == project_id,
                ProjectMember.is_deleted == False,
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def add_member(
        self, project_id: uuid.UUID, user_id: uuid.UUID, role: ProjectMemberRole
    ) -> ProjectMember:
        member = ProjectMember(project_id=project_id, user_id=user_id, role=role)
        self.session.add(member)
        await self.session.flush()
        await self.session.refresh(member)
        return member

    async def update_member_role(
        self, member: ProjectMember, role: ProjectMemberRole
    ) -> ProjectMember:
        member.role = role
        await self.session.flush()
        return member

    async def remove_member(self, member: ProjectMember, deleted_by: uuid.UUID) -> None:
        member.is_deleted = True
        member.deleted_at = datetime.now(timezone.utc)
        member.deleted_by = deleted_by
        await self.session.flush()

    async def get_projects_for_user(
        self, user_id: uuid.UUID, org_id: uuid.UUID
    ) -> list[tuple[Project, ProjectMemberRole]]:
        """Return all active projects in an org that a user is a member of."""
        stmt = (
            select(Project, ProjectMember.role)
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                and_(
                    Project.org_id == org_id,
                    ProjectMember.user_id == user_id,
                    ProjectMember.is_deleted == False,
                    Project.is_deleted == False,
                    Project.status != ProjectStatus.DELETED,
                )
            )
            .order_by(Project.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return [(row[0], row[1]) for row in result.all()]
