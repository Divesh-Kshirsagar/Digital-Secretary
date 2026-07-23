# Domain: Relationship Engine (Phase 5)

## Overview
The Relationship Engine brings the polymorphic graph capabilities of the Digital Secretary to life. By linking generic `entities` together through edges (`entity_relationships`), we can dynamically model any connection—such as Tasks blocking other Tasks, Notes referencing Decisions, or Requirements being implemented by Tasks. 

**Core Architectural Distinction**: We are storing *Entities + Relationships*, not a native graph database. The Graph is a **derived** concept built from these primitives.

## Traversal Philosophy
Relationships are not merely stored; they are designed to be *traversed*. Traversal is the engine that powers the entire system:
- **Search**: "Find all Tasks that implement Requirements belonging to Context X."
- **Secretary**: The AI navigates relationship edges to build context before answering questions.
- **Rule Engine**: Rules execute over traversals (e.g., "If all dependencies are DONE, mark this as READY").
- **Health Engine**: Risk cascades down dependency chains.
- **Graph Explorer**: Visualizing the neighborhood topology.

## Models & Database Schema

### `entity_relationships`
The table representing edges between any two entities in a project.

- `id`: UUIDv7 (Primary Key)
- `project_id`: UUID (Foreign Key to `projects.id`) - Ensures tenant isolation, security, and fast index scans.
- `source_entity_id`: UUID (Foreign Key to `entities.id`)
- `target_entity_id`: UUID (Foreign Key to `entities.id`)
- `relationship_type`: String Enum
- `created_source`: String Enum (`USER`, `AI`, `RULE_ENGINE`, `IMPORT`, `INTEGRATION`) - Origin of the relationship.
- `created_by`: UUID (Foreign Key to `users.id`, nullable if AI/System)
- `confidence`: Float (0.0 to 1.0) - Useful for tracking AI-suggested relationship certainty.
- `deleted_at`: DateTime (Soft delete to preserve audit history)
- `deleted_by`: UUID (Foreign Key to `users.id`)
- `created_at`, `updated_at`: DateTime

### Database Indexes
Graph traversal depends heavily on fast lookups. The following indexes are mandatory:
- `(project_id)`
- `(source_entity_id)`
- `(target_entity_id)`
- `(relationship_type)`
- `(project_id, source_entity_id)`
- `(project_id, target_entity_id)`

### Constraints
- **Unique Constraint**: `(source_entity_id, target_entity_id, relationship_type)` where `deleted_at IS NULL` to prevent duplicate active edges.
- **Check Constraint**: `source_entity_id != target_entity_id` to prevent self-referential relationships.

## Relationship Invariants (The Matrix)
Every relationship type defines immutable rules. The Relationship Service consults these invariants for validation, graph rendering, and AI reasoning. This centralizes behavior rather than scattering logic throughout the codebase.

| Type | Forward Label | Reverse Label | Directed? | Symmetric? | Allows Cycles? | Cross Project? | Affects Health? |
|---|---|---|---|---|---|---|---|
| **DEPENDS_ON** | Depends On | Required By | Yes | No | No (DAG) | No | Yes |
| **BLOCKS** | Blocks | Blocked By | Yes | No | No (DAG) | No | Yes |
| **IMPLEMENTS** | Implements | Implemented By | Yes | No | No (DAG) | No | Yes |
| **REFERENCES** | References | Referenced By | Yes | No | Yes | No | No |
| **MENTIONS** | Mentions | Mentioned In | Yes | No | Yes | No | No |
| **AFFECTS** | Affects | Affected By | Yes | No | Yes | No | Yes |
| **RELATED_TO** | Related To | Related To | No | Yes | Yes | No | No |

*Note on Symmetric (`RELATED_TO`)*: We store only ONE edge in the database. Because the invariant marks it as symmetric, the traversal engine treats `A -> B` identical to `B -> A`.

## Type-Level Validation Rules (Cardinality & Types)
The service must enforce what entity types can connect to each other.
- **Allowed**: `Task` -> implements -> `Requirement` (Many-to-Many).
- **Allowed**: `Task` -> depends_on -> `Task`.
- **Forbidden**: `Task` -> implements -> `Task`.
- **Forbidden**: `Requirement` -> depends_on -> `Requirement` (Requirements are decomposed via hierarchy/contexts, not dependent).

## REST API Endpoints
- `POST /api/v1/projects/{project_id}/relationships` - Create a relationship (performs relationship-specific invariant validation like DAG cycle checks).
- `DELETE /api/v1/projects/{project_id}/relationships/{relationship_id}` - Soft delete a relationship.
- `GET /api/v1/projects/{project_id}/entities/{entity_id}/relationships` - Get all incoming and outgoing edges for a specific entity.
- `GET /api/v1/projects/{project_id}/entities/{entity_id}/neighbors` - Fetch the adjacent nodes for graph rendering.

*(Note: A global `GET /graph` is deferred. Graph rendering will build from local neighborhood endpoints first to maintain performance).*

## AI / Digital Secretary
The AI Secretary is a first-class citizen of the Relationship Engine. It will:
- **Create**: Automatically link entities based on user prompts or content analysis.
- **Suggest**: Propose missing relationships (stored with lower `confidence` until user approval).
- **Explain**: Justify why two entities are linked.
- **Remove**: Prune stale or incorrect links.

## Frontend Implementation
- `RelationshipPicker`: A search/command palette component to find and select entities.
- `RelationshipChip`: A small, reusable inline component to display a related entity everywhere throughout the UI.
- `RelationshipInspector`: Embedded in the `EntityInspector`, showing edges grouped by their **Reverse and Forward Labels** (e.g., separating "Blocked By" and "Blocks").
- `GraphPreview`: A visual force-directed graph component centering on the current entity, derived from the `/neighbors` endpoint.
