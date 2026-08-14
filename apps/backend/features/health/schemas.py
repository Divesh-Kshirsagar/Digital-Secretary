from pydantic import BaseModel
from enum import Enum


class ProjectStatus(str, Enum):
    ON_TRACK = "ON_TRACK"
    AT_RISK = "AT_RISK"
    CRITICAL = "CRITICAL"


class HealthMetrics(BaseModel):
    health_score: int
    risk_score: int
    completion_percentage: float
    status: ProjectStatus

    # Detailed statistics for the dashboard
    total_entities: int
    completed_entities: int
    overdue_entities: int
    blocked_entities: int
    unowned_entities: int
    stale_entities: int
