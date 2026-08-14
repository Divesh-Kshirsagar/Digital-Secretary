# Digital Secretary - Rule Engine Domain

## Overview
The Rule Engine is a core deterministic backend system in DigitalSecretary responsible for evaluating the state of Entities, their Metadata, Schedules, Assignments, and Relationships to produce **derived metadata**. Unlike the AI layers which use probabilistic reasoning, the Rule Engine uses strict, unbending logic to highlight actionable states such as overdue tasks, blocked dependencies, or orphaned entities.

## Core Philosophy
1. **Deterministic Execution:** Rules must be strictly defined in code (Python) and evaluate predictably without LLM calls.
2. **Derived Metadata:** The output of rules is written directly into `EntityMetadata.data['rules']`. 
3. **No Direct UI:** The frontend never runs these rules. It merely reads the resulting `rules` object from the entity's metadata store to render UI elements (like red overdue badges or locked icons).
4. **Trigger-Based & Scheduled:** Rules run immediately when an entity is mutated (e.g., status changed, relationship added) and also via scheduled background jobs (e.g., to catch entities that become overdue passively as time passes).

## Default Deterministic Rules

The MVP Rule Engine evaluates the following standard rules:

### 1. Overdue (`is_overdue`)
- **Condition:** The entity has an `EntitySchedule.due_date` in the past, AND its `status` is NOT `DONE` or `CANCELLED`.
- **Output:** `{ "is_overdue": true, "days_overdue": X }`

### 2. Blocked (`is_blocked`)
- **Condition:** The entity has an `EntityRelationship` where it `DEPENDS_ON` or is `BLOCKED_BY` another entity, AND that target entity's `status` is NOT `DONE` or `CANCELLED`.
- **Output:** `{ "is_blocked": true, "blocking_entities": [uuid, uuid] }`

### 3. No Owner (`no_owner`)
- **Condition:** The entity `type` is `TASK` or `REQUIREMENT`, its `status` is NOT `DONE` or `CANCELLED`, and it has no records in `EntityAssignment`.
- **Output:** `{ "no_owner": true }`

### 4. Stale (`is_stale`)
- **Condition:** The entity is active (`TODO`, `IN_PROGRESS`, `REVIEW`) but `updated_at` is older than a configured threshold (e.g., 14 days).
- **Output:** `{ "is_stale": true }`

## Architecture & Implementation

### 1. Service Layer
The Rule Engine is implemented within `apps/backend/features/rules/engine.py`.
It exports a primary method:
```python
async def evaluate_entity(session: AsyncSession, entity: Entity) -> dict:
    # Runs all rules and returns a dict of violations
```

### 2. Metadata Storage
Instead of creating a new database table, rule violations are merged into the `EntityMetadata.data` JSONB column under a reserved `sys_rules` key to prevent collision with user metadata:
```json
{
  "sys_rules": {
    "is_overdue": true,
    "no_owner": true,
    "last_evaluated_at": "2026-08-14T12:00:00Z"
  },
  "user_key": "user_value"
}
```

### 3. Integration Points
- **Entity Service (`features/entities/service.py`):** Automatically triggers `evaluate_entity` after any update, creation, or assignment modification.
- **Relationship Service (`features/relationships/service.py`):** Triggers evaluation on both source and target entities when a relationship edge is created or removed (to update `is_blocked` status).
- **Scheduler (`core/scheduler.py`):** A nightly or hourly APScheduler cron job that runs `evaluate_entity` on all active entities to update time-sensitive rules like `is_overdue` and `is_stale`.

## Next Steps
- Implement the Python evaluation logic.
- Hook into the existing Entity update lifecycle.
- Expose the rules in the UI via the `EntityInspector`.
