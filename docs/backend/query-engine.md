# Query Engine Design

## Overview
The Query Engine is responsible for dynamically retrieving `Entity` records based on complex filtering, sorting, cursor pagination, and full-text search requirements. It serves as the foundation for all list views (Table, Board, Timeline) and allows users to build advanced queries.

## Architecture
The Query Engine consists of:
1.  **Frontend Query Builder:** A UI component for constructing advanced filters and translating them into a structured JSON query payload.
2.  **Query Payload Schema (`QueryRequest`):** A Pydantic model defining the structure of requests sent to the backend.
3.  **SQLAlchemy Query Builder:** A backend service that translates the `QueryRequest` into dynamic SQLAlchemy statements.
4.  **Cursor Pagination:** Standardized pagination logic utilizing UUIDv7 for consistent and sortable cursors.

## 1. Query Payload Schema (JSON)
Requests to the new `/api/v1/projects/{project_id}/entities/query` endpoint will use a POST method with the following structure:

```json
{
  "filters": [
    {
      "field": "entity_type",
      "operator": "eq",
      "value": "task"
    },
    {
      "field": "metadata.status",
      "operator": "in",
      "value": ["todo", "in_progress"]
    },
    {
      "field": "tags",
      "operator": "contains",
      "value": ["urgent"]
    }
  ],
  "logical_operator": "AND",
  "sort": [
    {
      "field": "created_at",
      "direction": "desc"
    }
  ],
  "search": "optional full text search query",
  "cursor": "uuid-v7-string-for-pagination",
  "limit": 50
}
```

### Supported Operators
*   `eq`: Equals
*   `neq`: Not equals
*   `in`: In array
*   `nin`: Not in array
*   `gt`, `gte`: Greater than, Greater than or equal
*   `lt`, `lte`: Less than, Less than or equal
*   `contains`: Array contains / String contains
*   `not_contains`: Array does not contain / String does not contain

## 2. Backend Implementation (`apps/backend/features/query/`)

*   **Router:** Exposes `POST /api/v1/projects/{project_id}/entities/query`.
*   **Service:** 
    *   Parses the `QueryRequest`.
    *   Dynamically builds a SQLAlchemy `select(Entity)` statement.
    *   Applies joins if filtering on related tables (e.g., `EntityMetadata`, `EntityTags`).
    *   Applies `where` clauses based on `filters`.
    *   Applies `order_by` based on `sort`.
    *   Handles cursor pagination (using `created_at` or UUIDv7 string bounds).
*   **Search:** Initial implementation will use `ilike` on `Entity.title` or `Entity.description`. Future iterations will integrate PostgreSQL Full Text Search (`tsvector`).

## 3. Frontend Implementation (`apps/frontend/src/features/query/`)
*   **`QueryBuilder` Component:** A dynamic form to add/remove filter rows (Field, Operator, Value).
*   **`FilterBar` Component:** A simpler summary bar showing active filters.
*   **Integration with Views:** Update the `ViewContainer` to pass the `SavedView.config.query` down to the `EntityList` (which will fetch from the new `/query` endpoint instead of the basic GET endpoint).

## 4. Cursor Pagination Implementation
Given that the project uses UUIDv7, which is naturally sortable by time:
*   Default sort is `id DESC` (newest first).
*   If a cursor is provided (e.g., `cursor="<uuid>"`), the where clause includes `Entity.id < :cursor` (if descending) or `Entity.id > :cursor` (if ascending).
*   This ensures stable pagination without offset drift.

## Next Steps
1. Create backend schemas (`QueryRequest`, `FilterCondition`, `SortCondition`).
2. Create backend service to translate `QueryRequest` to SQLAlchemy statements.
3. Expose the `POST /query` endpoint.
4. Update frontend API types.
5. Build frontend `FilterBuilder` component.
6. Connect the Table and Board views to the new `/query` endpoint.
