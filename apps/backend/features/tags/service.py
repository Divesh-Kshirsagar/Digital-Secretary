import uuid
from typing import Sequence

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from features.projects.repository import ProjectRepository
from features.projects.service import ProjectService
from features.tags.models import Tag, EntityTag
from features.tags.schemas import TagCreate, TagUpdate
from features.entities.models import Entity


class TagService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.project_service = ProjectService(ProjectRepository(db))

    async def _verify_project_access(self, project_id: uuid.UUID, user_id: uuid.UUID):
        # We assume member can read/write tags. If finer permissions exist, handle here.
        await self.project_service.require_membership(project_id, user_id)

    async def create_tag(
        self, project_id: uuid.UUID, tag_data: TagCreate, user_id: uuid.UUID
    ) -> Tag:
        await self._verify_project_access(project_id, user_id)

        # check if tag already exists in project
        existing = await self.db.execute(
            select(Tag).where(
                Tag.project_id == project_id,
                Tag.name == tag_data.name,
                Tag.is_deleted == False,
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tag '{tag_data.name}' already exists in this project",
            )

        tag = Tag(
            project_id=project_id,
            name=tag_data.name,
            color=tag_data.color,
        )
        self.db.add(tag)
        await self.db.commit()
        await self.db.refresh(tag)
        return tag

    async def get_tags(
        self, project_id: uuid.UUID, user_id: uuid.UUID
    ) -> Sequence[Tag]:
        await self._verify_project_access(project_id, user_id)
        result = await self.db.execute(
            select(Tag)
            .where(Tag.project_id == project_id, Tag.is_deleted == False)
            .order_by(Tag.name)
        )
        return result.scalars().all()

    async def update_tag(
        self,
        project_id: uuid.UUID,
        tag_id: uuid.UUID,
        tag_data: TagUpdate,
        user_id: uuid.UUID,
    ) -> Tag:
        await self._verify_project_access(project_id, user_id)

        tag = await self.db.get(Tag, tag_id)
        if not tag or tag.project_id != project_id or tag.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
            )

        if tag_data.name is not None and tag_data.name != tag.name:
            # check name conflict
            existing = await self.db.execute(
                select(Tag).where(
                    Tag.project_id == project_id,
                    Tag.name == tag_data.name,
                    Tag.is_deleted == False,
                )
            )
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Tag '{tag_data.name}' already exists",
                )
            tag.name = tag_data.name

        if tag_data.color is not None:
            tag.color = tag_data.color

        await self.db.commit()
        await self.db.refresh(tag)
        return tag

    async def delete_tag(
        self, project_id: uuid.UUID, tag_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        await self._verify_project_access(project_id, user_id)
        tag = await self.db.get(Tag, tag_id)
        if not tag or tag.project_id != project_id or tag.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
            )

        tag.is_deleted = True
        await self.db.commit()

    # --- Entity Tag assignments ---

    async def get_entity_tags(
        self, project_id: uuid.UUID, entity_id: uuid.UUID, user_id: uuid.UUID
    ) -> Sequence[EntityTag]:
        await self._verify_project_access(project_id, user_id)
        # Check if entity belongs to project
        entity = await self.db.get(Entity, entity_id)
        if not entity or entity.project_id != project_id or entity.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Entity not found"
            )

        result = await self.db.execute(
            select(EntityTag)
            .options(selectinload(EntityTag.tag))
            .where(
                EntityTag.entity_id == entity_id,
                EntityTag.is_deleted == False,
            )
        )
        # Filter out logically deleted tags as well
        return [et for et in result.scalars().all() if not et.tag.is_deleted]

    async def assign_tag_to_entity(
        self,
        project_id: uuid.UUID,
        entity_id: uuid.UUID,
        tag_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> EntityTag:
        await self._verify_project_access(project_id, user_id)

        # verify entity
        entity = await self.db.get(Entity, entity_id)
        if not entity or entity.project_id != project_id or entity.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Entity not found"
            )

        # verify tag
        tag = await self.db.get(Tag, tag_id)
        if not tag or tag.project_id != project_id or tag.is_deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
            )

        # check if already assigned
        existing = await self.db.execute(
            select(EntityTag).where(
                EntityTag.entity_id == entity_id,
                EntityTag.tag_id == tag_id,
                EntityTag.is_deleted == False,
            )
        )
        entity_tag = existing.scalar_one_or_none()
        if entity_tag:
            return entity_tag

        entity_tag = EntityTag(entity_id=entity_id, tag_id=tag_id)
        self.db.add(entity_tag)
        await self.db.commit()
        await self.db.refresh(entity_tag)

        # Load tag for response
        await self.db.refresh(entity_tag, ["tag"])
        return entity_tag

    async def remove_tag_from_entity(
        self,
        project_id: uuid.UUID,
        entity_id: uuid.UUID,
        tag_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> None:
        await self._verify_project_access(project_id, user_id)

        entity_tag = await self.db.execute(
            select(EntityTag).where(
                EntityTag.entity_id == entity_id,
                EntityTag.tag_id == tag_id,
                EntityTag.is_deleted == False,
            )
        )
        entity_tag = entity_tag.scalar_one_or_none()
        if not entity_tag:
            return  # Already removed or never existed

        entity_tag.is_deleted = True
        await self.db.commit()
