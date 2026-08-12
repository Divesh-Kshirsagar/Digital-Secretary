# Metadata Engine

## Philosophy
Metadata provides the structured attributes that make entities queryable, filterable, and trackable. While the Markdown document holds the unstructured narrative of an entity, metadata holds the facts.

The Metadata Engine is comprised of several domains:
1. **Core Attributes**: `status`, `priority`, `type`. These live directly on the `entities` table for maximum query performance.
2. **Scheduling**: `start_date`, `due_date`, `completed_at`. These live in a 1:1 `entity_schedule` table to avoid polluting the core entity table for items that don't need scheduling (e.g. Reference notes).
3. **Assignments**: `user_id`, `role` (Assignee, Reviewer, Follower). These live in a 1:N `entity_assignments` table to allow multi-user collaboration.
4. **Tags (Taxonomy)**: Custom categorization. Tags are scoped to a Project and can be attached to any entity within that project via `entity_tags`.

## Database Schema Additions (Tags)

### `tags`
Stores the project-scoped tags.
- `id`: UUID (PK)
- `project_id`: UUID (FK to `projects.id`)
- `name`: String (e.g. "bug", "frontend")
- `color`: String (e.g. "red", "blue" or Hex)
- `created_at`, `updated_at`: DateTime

### `entity_tags`
Maps entities to tags (Many-to-Many).
- `id`: UUID (PK)
- `entity_id`: UUID (FK to `entities.id`)
- `tag_id`: UUID (FK to `tags.id`)
- Unique constraint on `(entity_id, tag_id)`

## Future Considerations
- **Custom Fields (Properties)**: We currently have `entity_metadata` JSONB for arbitrary key-values, but a structured `properties` and `entity_properties` table (similar to Notion) could be implemented if strict schema enforcement is required per entity type.

## Implementation Steps (Phase 7)
1. **Backend Database**: Create `Tag` and `EntityTag` models, and generate Alembic migrations.
2. **Backend API**: Add endpoints to `features/metadata` or extend `features/entities` to handle tag creation, assignment, and entity scheduling/assignments.
3. **Frontend API**: Re-generate API types.
4. **Frontend UI**: 
   - Add a Tag Picker to the Entity Inspector.
   - Add a Date Picker for Start/Due dates.
   - Add a Member Picker for Assignments.
