# Phase 2 — Project Foundation

## Overview

Projects are the root container for all entities in Digital Secretary. Every project lives strictly inside an Organization. Projects have a lifecycle (active → archived → deleted) and carry separate preference tables for UX settings and AI secretary configuration.

## Database Schema

### `projects`

| Column | Type | Notes |
|---|---|---|
| `id` | UUID (v7) | PK |
| `org_id` | UUID | FK → organizations.id (CASCADE), INDEX |
| `name` | VARCHAR(255) | NOT NULL |
| `slug` | VARCHAR(255) | INDEX, unique per org |
| `description` | TEXT | nullable |
| `status` | ENUM | `active`, `archived`, `deleted` |
| `created_by` | UUID | FK → users.id (SET NULL) |
| `is_deleted` | BOOL | soft delete flag |
| `created_at` / `updated_at` / `deleted_at` / `deleted_by` | — | from CoreModel |

### `project_preferences`

| Column | Type | Default |
|---|---|---|
| `project_id` | UUID | FK → projects.id (CASCADE), UNIQUE |
| `default_view` | VARCHAR(64) | `list` |
| `default_layout` | VARCHAR(64) | `list` |
| `timezone` | VARCHAR(64) | `UTC` |
| `working_days` | VARCHAR(32) | `Mon,Tue,Wed,Thu,Fri` |
| `theme` | VARCHAR(64) | nullable |

### `project_secretary_preferences`

| Column | Type | Default |
|---|---|---|
| `project_id` | UUID | FK → projects.id (CASCADE), UNIQUE |
| `ai_tone` | VARCHAR(64) | `professional` |
| `ai_autonomy_level` | ENUM | `suggest` |
| `auto_capture` | BOOL | `false` |

### `project_members`

| Column | Type | Notes |
|---|---|---|
| `id` | UUID (v7) | PK |
| `project_id` | UUID | FK → projects.id (CASCADE), INDEX |
| `user_id` | UUID | FK → users.id (CASCADE), INDEX |
| `role` | ENUM | `owner`, `manager`, `contributor`, `viewer` |

## Lifecycle States

| Status | Description |
|---|---|
| `active` | Normal working state |
| `archived` | Hidden but preserved; no new entities allowed |
| `deleted` | Soft-deleted; hidden from all views |

## Role Permissions (Project Level)

| Action | Owner | Manager | Contributor | Viewer |
|---|---|---|---|---|
| View project | ✓ | ✓ | ✓ | ✓ |
| Edit details | ✓ | ✓ | — | — |
| Manage preferences | ✓ | ✓ | — | — |
| Add members | ✓ | ✓ | — | — |
| Change member roles | ✓ | — | — | — |
| Archive project | ✓ | — | — | — |
| Delete project | ✓ | — | — | — |

## Backend Structure

```
features/projects/
  __init__.py
  models.py          # Project, ProjectPreferences, ProjectSecretaryPreferences, ProjectMember
  schemas.py         # Full Pydantic schema set
  repository.py      # All SQLAlchemy queries
  service.py         # Lifecycle, permissions, preferences
  router.py          # 18 REST endpoints
  admin.py           # 4 SQLAdmin views
```

## API Routes

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/api/v1/organizations/{org_id}/projects` | Member | Create project |
| GET | `/api/v1/organizations/{org_id}/projects` | Member | List user's projects in org |
| GET | `/api/v1/projects/{project_id}` | Member | Get project with role |
| PATCH | `/api/v1/projects/{project_id}` | Owner/Manager | Update name/description |
| POST | `/api/v1/projects/{project_id}/archive` | Owner | Archive |
| POST | `/api/v1/projects/{project_id}/restore` | Owner | Restore from archive |
| DELETE | `/api/v1/projects/{project_id}` | Owner | Soft delete |
| GET | `/api/v1/projects/{project_id}/preferences` | Member | Get preferences |
| PATCH | `/api/v1/projects/{project_id}/preferences` | Owner/Manager | Update preferences |
| GET | `/api/v1/projects/{project_id}/secretary-preferences` | Member | Get secretary config |
| PATCH | `/api/v1/projects/{project_id}/secretary-preferences` | Owner/Manager | Update secretary config |
| GET | `/api/v1/projects/{project_id}/members` | Member | List members |
| POST | `/api/v1/projects/{project_id}/members` | Owner/Manager | Add member |
| PATCH | `/api/v1/projects/{project_id}/members/{user_id}/role` | Owner | Change role |
| DELETE | `/api/v1/projects/{project_id}/members/{user_id}` | Owner/Manager | Remove member |

## Architectural Decisions

- **Preferences in separate tables** — No JSON blobs on the Project row. This follows Domain Rule 6 (metadata in structured columns). Each preference table has a 1:1 FK to `projects`.
- **Both tables seeded on project creation** — `ProjectPreferences` and `ProjectSecretaryPreferences` are created immediately in `create_project()`. No lazy creation needed.
- **Creator becomes OWNER** — same pattern as organizations.
- **`status` column vs soft delete** — `status` tracks the business lifecycle (active/archived). `is_deleted` is the physical soft delete. They are independent: a project can be archived (`status=archived`, `is_deleted=False`) or truly deleted (`is_deleted=True`, `status=deleted`).
- **Migration** — Alembic revision `66cdbbdd29af` (add_projects_tables). Applied and verified.
