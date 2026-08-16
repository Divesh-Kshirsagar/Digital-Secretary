# Digital Secretary - Audit & Activity Logs

## Overview
To provide a comprehensive history of changes and team activity, DigitalSecretary maintains two distinct logs:
1. **Audit Logs:** Immutable, low-level records of every mutation (Create, Update, Delete) on core entities.
2. **Activity Logs:** High-level, human-readable events (e.g., "User X completed Task Y") meant for the frontend feed.

## Database Schema

### `audit_logs`
A system-level table capturing the exact delta of database changes.
- `id` (UUID, Primary Key)
- `entity_type` (String, e.g., 'Entity', 'Project', 'Relationship')
- `entity_id` (UUID)
- `action` (String, 'CREATE', 'UPDATE', 'DELETE')
- `actor_id` (UUID, Nullable for system actions)
- `changes` (JSONB): Stores the old and new values of changed fields.
- `created_at` (Timestamp)

### `activity_logs`
A user-facing table that aggregates or translates audit events into meaningful feed items.
- `id` (UUID, Primary Key)
- `project_id` (UUID)
- `entity_id` (UUID, Nullable)
- `actor_id` (UUID)
- `action_type` (String, e.g., 'STATUS_CHANGED', 'COMMENT_ADDED', 'ENTITY_CREATED')
- `summary` (String, e.g., "changed status from TODO to DONE")
- `metadata` (JSONB): Any extra context needed to render the feed.
- `created_at` (Timestamp)

## Implementation Strategy
To ensure no mutations are missed without cluttering every service function:
- **Audit Logs:** Implemented via SQLAlchemy Event Listeners (`before_flush`). This guarantees that *every* change to a tracked model is recorded automatically, regardless of which API endpoint triggered it.
- **Activity Logs:** Also generated via the SQLAlchemy listener when semantic meaning is known (e.g., generating an `activity_log` specifically when `status` changes or when entities are created/deleted).

## Scoping
For MVP Phase 11:
1. Database models in `features/audit/models.py`.
2. SQLAlchemy Event Listener interceptor in `features/audit/interceptor.py` registered in `core/database.py`.
3. REST API endpoint `GET /api/v1/projects/{project_id}/activity` for querying project activity feed.
4. Frontend `ProjectActivityFeed` sidebar component integrated with TanStack Query.
