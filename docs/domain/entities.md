# Domain: Core Entity System (Phase 4)

## Overview
Entities are the atomic units of work and knowledge within a Project in the Digital Secretary platform. 
Instead of having separate database tables for `tasks`, `notes`, `requirements`, etc., we use a **Single Table Inheritance** or polymorphic pattern. This ensures that relationships (Phase 5) and views (Phase 6) can operate uniformly across all types of data.

## Models & Database Schema

### 1. `entities`
The central table for all units of work.
- `id`: UUIDv7 (Primary Key)
- `project_id`: UUID (Foreign Key to `projects.id`)
- `context_id`: UUID (Foreign Key to `contexts.id`, Optional) - The primary context this belongs to.
- `type`: String Enum (`TASK`, `REQUIREMENT`, `DECISION`, `MEETING`, `RISK`, `REFERENCE`, `NOTE`)
- `title`: String(255)
- `status`: String Enum (`DRAFT`, `TODO`, `IN_PROGRESS`, `REVIEW`, `DONE`, `CANCELLED`)
- `priority`: String Enum (`LOW`, `MEDIUM`, `HIGH`, `URGENT`, `NONE`)
- `creator_id`: UUID (Foreign Key to `users.id`)
- `is_deleted`: Boolean (Soft delete)
- `created_at`, `updated_at`: DateTime

### 2. `entity_documents`
Contains the rich markdown content/body for an entity. Separated to keep the `entities` table lightweight for bulk listing.
- `entity_id`: UUID (Primary Key, Foreign Key to `entities.id`)
- `content`: Text (Markdown)
- `format`: String (`MARKDOWN`)

### 3. `entity_assignments`
Tracks which users are responsible/assigned to an entity.
- `id`: UUIDv7
- `entity_id`: UUID (Foreign Key to `entities.id`)
- `user_id`: UUID (Foreign Key to `users.id`)
- `role`: String Enum (`ASSIGNEE`, `REVIEWER`, `FOLLOWER`)

### 4. `entity_schedule`
Tracks temporal data for an entity (due dates, start dates).
- `entity_id`: UUID (Primary Key, Foreign Key to `entities.id`)
- `start_date`: DateTime (Optional)
- `due_date`: DateTime (Optional)
- `completed_at`: DateTime (Optional)

### 5. `entity_metadata`
JSONB column for storing type-specific arbitrary data (e.g., meeting location, risk severity).
- `entity_id`: UUID (Primary Key, Foreign Key to `entities.id`)
- `data`: JSONB

## Core Principles
1. **Universal Representation**: Every item (task, note, decision) is an Entity. They share the same UUID space and table.
2. **Lazy Loading Content**: `entity_documents` is broken out into a separate table. The frontend lists should NEVER fetch documents, only the `entities` row. The document is fetched when viewing the entity details.
3. **No Direct User Mentions**: Handled via `entity_assignments` to allow strict relational integrity.
4. **Context Association**: Entities live in a `project` and optionally within a `context`. While Phase 3 allowed many-to-many context mapping (`entity_contexts`), for MVP Phase 4, a primary `context_id` on the entity is sufficient and optimal for tree-view mapping.

## REST API Endpoints
- `GET /api/v1/projects/{project_id}/entities` - List entities (supports filters for type, status, context_id)
- `POST /api/v1/projects/{project_id}/entities` - Create entity
- `GET /api/v1/projects/{project_id}/entities/{entity_id}` - Get full entity (with document, schedule, assignments)
- `PATCH /api/v1/projects/{project_id}/entities/{entity_id}` - Update entity
- `DELETE /api/v1/projects/{project_id}/entities/{entity_id}` - Delete entity
- `PUT /api/v1/projects/{project_id}/entities/{entity_id}/document` - Update markdown content
- `POST /api/v1/projects/{project_id}/entities/{entity_id}/assignments` - Assign a user

## Frontend Implementation
- `EntityEditor`: A universal form for creating/editing the core entity fields (title, status, priority).
- `MarkdownEditor`: A generic rich-text/markdown component to edit `entity_documents`.
- `EntityInspector`: A right-side panel that displays metadata, assignments, and schedule.
- `EntityList`: A generic list view to display entities in the `ProjectWorkspace`.
