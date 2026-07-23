# Branch Requirements: feat/relationships (Phase 5 - Relationship Engine)

## Overview
This branch introduces polymorphic graph relationships between entities (`depends_on`, `blocks`, `mentions`, etc.), enabling the Digital Secretary to understand how tasks, notes, and decisions connect to each other.

## Acceptance Criteria
1. **Database Strictness**: `EntityRelationship` must have unique constraints on `(source_entity_id, target_entity_id, relationship_type)` to prevent duplicate edges.
2. **Cycle Prevention**: The backend service must prevent cyclic dependencies for directional relationships (like `blocks` or `depends_on`). For example, if Task A blocks Task B, Task B cannot block Task A.
3. **Frontend UI**:
   - The UI must have a `RelationshipPicker` component that allows searching for other entities within the same project.
   - The UI must have a `RelationshipPanel` (embedded in `EntityInspector`) that displays incoming and outgoing edges grouped by type.
   - The UI must include a `GraphPreview` that visualizes the nodes and edges for a given entity context.
4. **Testing**: `tests/integration/test_relationships.py` must programmatically verify that cycle creation is rejected with a 400 Bad Request error.
