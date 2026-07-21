# Domain Model Specification

## Immutable Architectural Rules
These are constraints that future development should not violate without an explicit ADR:

1. Every meaningful project artifact is represented as an Entity.
2. Projects are containers; they never directly own tasks, notes, or decisions.
3. Relationships are first-class records, never embedded fields.
4. Views never store or duplicate entity data; they only define queries.
5. Layouts never contain business logic; they only render query results.
6. Metadata is stored in structured columns/tables; Markdown stores document content only.
7. The backend is the single source of truth for all business rules.
8. AI may suggest changes but never becomes the authoritative source of project state.
9. Every persistent object uses UUIDv7 and supports soft deletion.
10. The schema should be extensible without requiring new tables for every new entity type.

## 1. Introduction
* Purpose of the document: Define the architectural foundation of the Digital Secretary.
* Scope: Data structures, entity models, philosophies, and the core implementation contract for developers.
* Design goals: Build an opinionated, backend-first, deterministic project knowledge application.
* Non-goals: Full-scale project management tool for large enterprise agile frameworks, unstructured scratchpads.
* Relationship to other documentation: This is the constitution. All feature specifications (e.g., organizations, projects, metadata) inherit from these definitions.

## 2. Product Philosophy
* **Digital Secretary philosophy**: The user manages the project; the application manages project knowledge.
* **Project knowledge vs project management**: Focuses on what is true about the project, not just process workflows.
* **Single source of truth**: The backend dictates state, permissions, and health.
* **Opinionated architecture**: Strict rules over flexibility (e.g., rigid entity definitions over infinite custom schemas initially).
* **Backend-first design**: Heavy logic remains on the backend.
* **Deterministic systems before AI**: The core works purely without AI. AI augments the deterministic foundation.

## 3. Domain Overview
```text
Organization
    │
Projects
    │
Entities
    │
Metadata
    │
Relationships
    │
Contexts
    │
Views
```
* **Organization**: The top-level tenant bounding users, projects, and permissions.
* **Projects**: Pure structural containers.
* **Entities**: The core units of meaning (Tasks, Notes, Decisions).
* **Metadata**: Structured attributes defining the entity's state.
* **Relationships**: Links between entities forming the knowledge graph.
* **Contexts**: Dynamic bounds that group work logically (replacing "sprints").
* **Views**: Declarative queries mapping entities into visible layouts.

## 4. Domain Principles
* Everything meaningful is an Entity.
* Projects are containers.
* Views never own data.
* Relationships are first-class.
* Metadata is structured.
* Markdown stores only document content.
* AI never becomes the source of truth.
* Rules operate on metadata.
* UI is a projection of the database.

## 5. Entity System
* **Why one Entity table exists**: Enables universal searching, cross-linking, and common metadata fields without complex JOINs or polymorphic queries.
* **Why Tasks, Notes, Decisions are not different tables**: They share 90% of the same lifecycle (authorship, creation, status, ownership). Differentiating them via `entity_type` simplifies the graph.
* **Entity lifecycle**: Draft, Active, Completed, Archived, Deleted.
* **Entity states**: Defined by explicit statuses stored in metadata.
* **Inheritance philosophy**: Sub-types share the core model and utilize specific metadata or document structures.
* **Entity ownership**: Entities are owned by contexts, assigned to users, but globally exist within a Project.
* **Entity extensibility**: Handled through future `custom_fields` or `entity_properties`.

## 6. Entity Types
Supported entities: Task, Requirement, Meeting, Decision, Risk, Reference, Note.
* **Task**: Purpose is actionable work. Expected metadata: Status, Priority, Due Date. Lifecycle: Backlog -> In Progress -> Done.
* **Requirement**: System or business constraint. Typical relationships: blocks, implemented_by.
* **Decision**: Architectural or product choice (ADR).
* **Meeting**: Temporal event. Includes attendees metadata and summary document.
* **Risk**: Tracked potential impact.
* **Reference**: Immutable or external knowledge reference.
* **Note**: Unstructured text, baseline entity.

## 7. Entity Metadata
* **Core metadata**: Title, Description (excerpt), Dates.
* **Organizational metadata**: Tags, contexts.
* **Timeline metadata**: Created_at, Updated_at, Scheduled_at, Due_at.
* **Ownership metadata**: Author_id, Assignee_ids.
* **Derived metadata**: Computed by Health Engine/Rule Engine (e.g. `is_overdue`).
* *Philosophy*: Users edit core/timeline metadata; system updates derived metadata.

## 8. Entity Documents
* **Markdown philosophy**: Documents use Markdown for rich text but do NOT store metadata in frontmatter.
* **Normalization**: Markdown is stored cleanly and rendered client-side.
* **Storage**: A 1:1 relation table `entity_documents` separates heavy text payloads from fast entity queries.
* **Why separated**: Performance during list/view queries.

## 9. Relationships
* **Relationship philosophy**: The knowledge graph requires explicit, queryable links.
* **Why first-class**: JSON arrays inside entities are un-queryable for impact analysis and bidirectional traversal.
* **Types**: depends_on, blocks, mentions, references, implements, affects, related_to.
* **Validation**: Directed graphs with cycle detection. Backend prevents circular `blocks`.

## 10. Context System
* **Replaces**: Sprints, Modules, Phases, Clients, Versions.
* **Why**: Contexts are dynamic and hierarchical. An entity can belong to "V1 Launch" and "Frontend".
* **Hierarchy**: Contexts can be nested.
* **Attributes**: Colors, icons.

## 11. Views
* **Philosophy**: Views never own data. They are declarative queries against the Entity table.
* **System Views**: Immutable pre-defined views (Tasks, Notes).
* **User Views**: Custom saved filters.
* **Temporary Views**: Ad-hoc filters or search results.
* **AI Views**: Generated dynamically based on user prompts (e.g., "Show me blocked tasks").

## 12. Layout System
* **Separation**: Layouts are independent from Views. A View (query) can be rendered as Table, Board, List, Timeline, Calendar, or Graph.
* **Purpose**: Layouts dictate only visual presentation and interaction constraints (e.g., Board requires a status column).

## 13. Project Model
* **Projects**: Containers forming the boundary of the knowledge graph.
* **Lifecycle**: Active, Archived, Soft Deleted.
* **Ownership & Visibility**: Tied to Organization members.

## 14. Project Preferences
* Configures default behaviors: Default view, layout, timezone, working days, theme, notification defaults.
* **Secretary preferences**: AI tone, autonomy level, automation settings.

## 15. Organization Model
* The billing and identity boundary. Supports multiple projects, members, and custom roles.

## 16. Membership Model
* Users belong to Organizations and optionally explicitly to Projects.
* Roles cascade permissions downwards.

## 17. Tag System
* Lightweight, ad-hoc organization. Differs from Contexts (which have hierarchy and lifecycle).

## 18. File Architecture (Future)
* Postponed to Phase 16.
* Files will use a storage abstraction (S3/Cloudflare R2), linked via `entity_files`. Content is not embedded in the DB.

## 19. Audit Model
* All destructive actions use soft deletes. History is appended to `audit_logs` for restoration and timeline visualization.

## 20. IDs
* UUIDv7 used globally for chronological sorting natively within the primary key and offline support readiness.

## 21. Frontend Philosophy
* **Frontend owns**: Rendering, interaction, local state (Zustand), Server State caching (React Query).
* **Backend owns**: Rules, business logic, permissions, queries, metadata computation. UI is simply a projection.

## 22. Query Model
* Uses dynamic filtering, sorting, grouping via a structured payload. Employs Cursor pagination for infinite scroll.

## 23. API Design
* Standardized REST endpoints. Strict payload structures `{data, meta, error}`. Cursor pagination headers.

## 24. Database Schema
* The implementation contract. All tables, columns, constraints must align with these domain principles.

## 25. Future Expansion
* Defines the boundary post-MVP (Phase 13): Files, collaborative editing, graph analytics, embeddings, offline mode.

## 26. Architectural Decisions (ADRs)
* Explains *why* (Why UUIDv7, Why Context over Sprint, Why separate layouts, Why unified Entity table).

---

# Database Appendix
* `organizations`, `organization_members`
* `projects`, `project_preferences`, `project_secretary_preferences`, `project_members`
* `entities`, `entity_documents`, `entity_metadata`, `entity_assignments`, `entity_schedule`
* `entity_relationships`, `contexts`, `entity_contexts`
* `tags`, `entity_tags`
* `files`, `entity_files`
* `saved_views`, `audit_logs`, `activity_logs`

# Entity Relationship Diagram
(To be generated during implementation)

# Frontend Architecture
```text
Project -> View -> Query -> Entities -> Layout -> Renderer
```
(No distinct "Tasks Page" or "Notes Page" exists, only query renderers).

# Secretary Integration
* AI operates via:
```text
Conversation -> Structured Extraction -> Entity Operations -> Relationship Operations -> Metadata Updates -> Rule Engine -> Health Engine -> Conversation Response
```
* Never directly edits the database. Operates strictly through internal service boundaries.
