import uuid
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from features.entities.models import Entity, EntityStatus
from features.projects.models import Project
from .schemas import HealthMetrics, ProjectStatus


async def _require_project(session: AsyncSession, project_id: uuid.UUID) -> Project:
    project = await session.get(Project, project_id)
    if not project or project.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project not found."
        )
    return project


async def compute_project_health(
    session: AsyncSession, project_id: uuid.UUID
) -> HealthMetrics:
    await _require_project(session, project_id)

    stmt = (
        select(Entity)
        .options(selectinload(Entity.metadata_store))
        .where(Entity.project_id == project_id, Entity.is_deleted == False)
    )
    result = await session.execute(stmt)
    entities = result.scalars().all()

    total_entities = len(entities)
    completed_entities = 0
    overdue_entities = 0
    blocked_entities = 0
    unowned_entities = 0
    stale_entities = 0

    for entity in entities:
        if entity.status in (EntityStatus.DONE.value, EntityStatus.CANCELLED.value):
            completed_entities += 1
            continue

        if entity.metadata_store and "sys_rules" in entity.metadata_store.data:
            rules = entity.metadata_store.data["sys_rules"]
            if rules.get("is_overdue"):
                overdue_entities += 1
            if rules.get("is_blocked"):
                blocked_entities += 1
            if rules.get("no_owner"):
                unowned_entities += 1
            if rules.get("is_stale"):
                stale_entities += 1

    completion_percentage = (
        (completed_entities / total_entities * 100) if total_entities > 0 else 0.0
    )

    # Calculate Health Score (0 - 100)
    health_score = 100
    health_score -= overdue_entities * 5
    health_score -= stale_entities * 2
    health_score -= blocked_entities * 10
    health_score = max(0, min(100, health_score))

    # Calculate Risk Score (0 - 100)
    risk_score = 0
    risk_score += unowned_entities * 10
    # Simple block count to risk proxy (we don't compute exact transitive blocking depth for MVP)
    risk_score += blocked_entities * 5
    risk_score += overdue_entities * 5
    risk_score = max(0, min(100, risk_score))

    # Determine Project Status
    if health_score > 80 and risk_score < 20:
        proj_status = ProjectStatus.ON_TRACK
    elif health_score < 50 or risk_score > 50:
        proj_status = ProjectStatus.CRITICAL
    else:
        proj_status = ProjectStatus.AT_RISK

    # Special case: no active entities = on track
    if total_entities == 0 or total_entities == completed_entities:
        proj_status = ProjectStatus.ON_TRACK

    return HealthMetrics(
        health_score=health_score,
        risk_score=risk_score,
        completion_percentage=completion_percentage,
        status=proj_status,
        total_entities=total_entities,
        completed_entities=completed_entities,
        overdue_entities=overdue_entities,
        blocked_entities=blocked_entities,
        unowned_entities=unowned_entities,
        stale_entities=stale_entities,
    )
