# Views and Layouts Domain

## 1. Core Philosophy
The Digital Secretary acts as a knowledge graph, capturing Entities and their relationships. However, raw graph data is rarely actionable on its own. **Views** are the lens through which users interact with this knowledge. A View is a purely functional construct—it stores no entity data, only the *configuration* of how to query, filter, and render that data.

## 2. Core Concepts

### 2.1 The View
A View encapsulates everything needed to render a specific slice of project data:
- **Layout Type:** How the data is visually represented (e.g., Table, Board, List).
- **Scope:** The boundary of the query (e.g., a specific Project, or a specific Context).
- **Filters:** Rules for including/excluding entities (e.g., `status = 'TODO' AND type = 'TASK'`).
- **Sorts:** Ordering rules (e.g., `priority DESC`, `created_at ASC`).
- **Grouping:** Categorization rules (e.g., group by `status` or `assignee`).
- **Display Configuration:** Layout-specific settings (e.g., column visibility and widths in a Table, card size in a Board).

### 2.2 System vs. User Views
- **System Views:** Immutable default views provisioned automatically (e.g., "All Tasks", "Recent Decisions", "Overdue Requirements"). They ensure every project has a sensible default baseline.
- **User Views:** Custom views created, saved, and shared by users.

## 3. Data Model

### `saved_views` Table
- `id`: UUIDv7, Primary Key
- `project_id`: UUID, Foreign Key to `projects.id`
- `context_id`: UUID, Foreign Key to `contexts.id` (Nullable. If set, view is scoped to this context)
- `name`: String(255)
- `description`: Text (Nullable)
- `is_system`: Boolean (Default: false)
- `layout_type`: Enum (`TABLE`, `BOARD`, `LIST`, `TIMELINE`, `CALENDAR`, `GRAPH`)
- `config`: JSONB (Stores `filters`, `sorts`, `group_by`, `display_config`)
- Standard audit fields (`created_at`, `updated_at`, `creator_id`, `is_deleted`, `deleted_at`)

## 4. Layout Engine

The frontend Layout Engine interprets a View's `config` and renders the appropriate React components.

### 4.1 Layout Types
1. **Table:** High-density data grid. Good for bulk editing, sorting, and scanning many metadata fields.
2. **Board (Kanban):** State-based workflow visualization. Groups entities into columns (e.g., by `status` or `priority`). Supports drag-and-drop state changes.
3. **List:** Simple, linear feed. Good for reading content-heavy entities like Notes or Decisions.
4. **Timeline/Calendar:** Time-based visualization (requires `due_date` or `start_date` metadata).
5. **Graph:** The Network Context viewer (already implemented in Phase 5), but now configurable as a saved view with specific filters.

### 4.2 Separation of Concerns
- **Backend:** Responsible for storing the view configurations and executing the dynamic queries they generate. (Note: The actual dynamic query builder is planned for Phase 8. For Phase 6, we will build the schema and basic view management, and use simple API endpoints for fetching).
- **Frontend:** Responsible for providing the UI to edit view configurations (Search Builder, Column Toggles) and the Renderers for each layout type.

## 5. Implementation Roadmap (Phase 6)
1. **Database Schema:** Create the `saved_views` model and Alembic migrations.
2. **Backend API:** Create `apps/backend/features/views/` (schemas, models, repository, service, router) to CRUD views.
3. **Frontend Integration:**
   - Generate OpenAPI types.
   - Build a `ViewHeader` component to switch between views and edit configuration.
   - Build the foundational `LayoutEngine` component that switches rendering based on `layout_type`.
   - Implement basic `TableView` and `BoardView` renderers for MVP.
