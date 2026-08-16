from uuid import UUID
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from features.audit.models import ActivityLog


async def get_project_activity(
    session: AsyncSession, project_id: UUID
) -> list[ActivityLog]:
    stmt = (
        select(ActivityLog)
        .where(ActivityLog.project_id == project_id)
        .order_by(desc(ActivityLog.created_at))
        .limit(50)
    )
    result = await session.execute(stmt)
    return list(result.scalars().all())
