# Context System Specification

## 1. Overview
Contexts are the fundamental grouping mechanism in Digital Secretary, replacing traditional rigid structures like sprints, modules, phases, clients, or tags. They are hierarchical, visually identifiable, and form the basis of how users browse and filter project knowledge.

## 2. Core Concepts
- **Dynamic Grouping**: An entity (e.g., a Task or Note) can belong to multiple contexts simultaneously (e.g., "V1 Launch" and "Frontend").
- **Hierarchy**: Contexts can be nested. A context can have a `parent_id`. For example, "Q3 Sprints" -> "Sprint 1".
- **Visuals**: Each context has a customizable icon and color to quickly identify it in lists and graphs.
- **Scoping**: Contexts are scoped to a `Project`.

## 3. Database Schema

### Table: `contexts`
- `id` (UUIDv7, PK)
- `project_id` (UUID, FK to `projects`)
- `parent_id` (UUID, nullable, FK to `contexts`)
- `name` (String, max 255)
- `description` (Text, nullable)
- `color` (String, nullable) - Hex code or predefined tailwind class
- `icon` (String, nullable) - Lucide icon name
- `is_deleted` (Boolean, default False)
- `created_at` (Timestamp)
- `updated_at` (Timestamp)

### Table: `entity_contexts` (Cross-reference table, Future-proofing for Phase 4)
*Note: The `entities` table doesn't exist yet, but we will define this cross-reference table conceptually. We may mock it or implement it alongside the entity system in Phase 4.*
- `entity_id` (UUID, FK to `entities`)
- `context_id` (UUID, FK to `contexts`)
- `created_at` (Timestamp)

*For Phase 3, we will only build the `contexts` table and the CRUD management APIs and frontend components for Contexts.*

## 4. Features & APIs (Phase 3)
- **CRUD Operations**: Create, Read, Update, Soft Delete contexts.
- **Hierarchy API**: Fetch a flat list or a nested tree of contexts for a project.
- **Validation**: Ensure no circular dependencies in `parent_id` (e.g., A -> B -> A).

## 5. Frontend Components
- **Context Explorer**: A sidebar or dedicated page to browse the context hierarchy.
- **Context Manager**: A modal or drawer to create, edit, and configure context details (colors, icons, parent).
- **Context Badge**: A reusable small component showing the context's icon, color, and name.
