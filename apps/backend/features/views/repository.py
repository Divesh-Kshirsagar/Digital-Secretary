from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import SavedView
from .schemas import SavedViewCreate, SavedViewUpdate


class ViewRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, view_id: UUID) -> SavedView | None:
        stmt = select(SavedView).where(
            SavedView.id == view_id, SavedView.is_deleted == False
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_multi(
        self, project_id: UUID, context_id: UUID | None = None
    ) -> Sequence[SavedView]:
        stmt = select(SavedView).where(
            SavedView.project_id == project_id, SavedView.is_deleted == False
        )
        if context_id:
            stmt = stmt.where(SavedView.context_id == context_id)

        # Order by system views first, then name
        stmt = stmt.order_by(SavedView.is_system.desc(), SavedView.name.asc())
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def create(
        self, project_id: UUID, creator_id: UUID, obj_in: SavedViewCreate
    ) -> SavedView:
        db_obj = SavedView(
            project_id=project_id,
            creator_id=creator_id,
            **obj_in.model_dump(exclude_unset=True),
        )
        self.session.add(db_obj)
        await self.session.flush()
        return db_obj

    async def update(self, db_obj: SavedView, obj_in: SavedViewUpdate) -> SavedView:
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        self.session.add(db_obj)
        await self.session.flush()
        return db_obj

    async def delete(self, db_obj: SavedView) -> SavedView:
        db_obj.is_deleted = True
        self.session.add(db_obj)
        await self.session.flush()
        return db_obj
