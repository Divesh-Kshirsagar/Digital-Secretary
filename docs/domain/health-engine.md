# Digital Secretary - Health Engine Domain

## Overview
The Health Engine is the aggregation layer of DigitalSecretary. While the Rule Engine computes deterministic violations on individual **Entities** (e.g., this task is overdue), the Health Engine aggregates these atomic rule outputs, metadata, and relationships to evaluate the overall state of macro-structures, primarily **Projects** and **Contexts**.

It distills complex project data into simple, actionable metrics: Health Score, Risk Score, Activity Score, and overall Project Status.

## Core Metrics

### 1. Completion Percentage
- **Definition:** The ratio of completed items to total active items.
- **Formula:** `(Count(DONE) + Count(CANCELLED)) / Total Entities`
- **Scope:** Can be evaluated at the Project root or filtered by a specific Context.

### 2. Health Score (0 - 100)
- **Definition:** A measure of how cleanly the project is executing according to plan.
- **Deductions:**
  - `-5 points` for every `is_overdue` task.
  - `-2 points` for every `is_stale` task.
  - `-10 points` for tasks blocked by overdue tasks.
- **Base:** Starts at 100. Lower bound is 0.

### 3. Risk Score (0 - 100)
- **Definition:** A forward-looking measure of potential failure or bottlenecking.
- **Additions:**
  - `+10 points` for every requirement or critical task with `no_owner`.
  - `+5 points` for entities with a high outbound `BLOCKS` count (bottleneck risk).
  - `+15 points` for overdue items that are blocking other active items.
- **Base:** Starts at 0. Upper bound is 100. Higher is worse.

### 4. Activity Score (0 - 100)
- **Definition:** A measure of project velocity and team engagement over a rolling window (e.g., last 7 days).
- **Calculation:** Based on the volume of entity creations, status transitions, and relationship updates.

### 5. Project Status
- **Definition:** A categorical summary derived from the Health and Risk scores.
- **Categories:**
  - **ON_TRACK:** Health > 80, Risk < 20.
  - **AT_RISK:** Health between 50-80, OR Risk between 20-50.
  - **CRITICAL:** Health < 50, OR Risk > 50.

## Architecture & Implementation

### 1. Service Layer
The Health Engine lives in `apps/backend/features/health/engine.py`.
```python
async def compute_project_health(session: AsyncSession, project_id: UUID) -> dict:
    # Aggregates entities and returns health metrics
```

### 2. Storage
Unlike Entity rules which are stored in JSONB, Project Health is highly dynamic and meant for dashboards.
- **MVP Approach:** Computed on-the-fly when requesting the Project Dashboard via a dedicated API endpoint (`GET /api/v1/projects/{id}/health`).
- **Post-MVP Approach:** A materialized view or a `project_health_snapshots` table to track metrics over time for historical charts.

### 3. API Integration
The engine exposes an endpoint that the frontend Dashboard consumes. The frontend uses these metrics to render charts, progress bars, and warning banners.

## Interaction with AI Secretary
The AI Secretary is a primary consumer of the Health Engine. When a user asks "How is the project doing?", the AI fetches the Health Engine's output payload. If the status is `AT_RISK`, the AI will explicitly reference the Risk Score and extract the specific Rule Engine violations (e.g., unowned requirements) that caused the high risk score.
