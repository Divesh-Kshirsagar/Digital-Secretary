# Digital Secretary Implementation Plan

## Phase 0 — Domain Specification (Current Phase)
- [ ] Finalize Product philosophy, Domain principles, Core domain model, Entity philosophy, Metadata philosophy, Relationship philosophy, Context philosophy, View philosophy, Layout philosophy, Project philosophy, Secretary philosophy, ADRs.
- [ ] Deliverable: `docs/domain/core-domain-model.md`

## Phase 1 — Organization Foundation
- [ ] Build multi-tenancy.
- [ ] Database: `organizations`, `organization_members`, `roles`, `permissions`.
- [ ] Backend: CRUD Organizations, Invite Members, Member Management, Role Management.
- [ ] Frontend: Organization Switcher, Organization Settings, Member Management, Invitation Flow.
- [ ] Deliverable: `docs/domain/organizations.md`

## Phase 2 — Project Foundation
- [ ] Projects become the root container.
- [ ] Database: `projects`, `project_preferences`, `project_secretary_preferences`, `project_members`.
- [ ] Features: Create, Archive, Delete, Settings, Preferences, Members.
- [ ] Frontend: Projects Dashboard, Project Creation, Project Settings, Project Preferences.
- [ ] Deliverable: `docs/domain/projects.md`

## Phase 3 — Context System
- [x] Database: `contexts`, `entity_contexts`.
- [x] Features: Nested contexts, Context hierarchy, Context colors/icons, Context filtering.
- [x] Frontend: Context Explorer, Context Sidebar, Context Manager.
- [x] Deliverable: `docs/domain/contexts.md`

## Phase 5 — Relationship Engine (feat/relationships)
- [x] Database: Create `EntityRelationship` model and alembic migration `add_entity_relationships_table`.
- [x] Backend: Create `apps/backend/features/relationships/` (schemas, service, router) and handle cycle validation.
- [x] Frontend: Regenerate OpenAPI types.
- [x] Frontend: Create `RelationshipPanel.tsx` in `apps/frontend/src/features/relationships/components/`.
- [x] Frontend: Create `RelationshipPicker.tsx` searchable dropdown.
- [x] Frontend: Create `GraphPreview.tsx` using a force-directed graph library.
- [x] UI Integration: Embed `RelationshipPanel` into `EntityInspector.tsx`.
- [x] Testing: Write integration tests in `tests/integration/test_relationships.py` for graph boundaries and cycle prevention.
## Phase 6 — Views & Layout Engine ⭐⭐⭐
- [x] Database: `saved_views`.
- [ ] Views: System Views (Tasks, Notes, etc.), User Views, Temporary Views.
- [x] Layout Engine: Table, Board.
- [ ] *DEFERRED*: Timeline, Calendar, Tree/Hierarchy views (moving to Phase 14 or later).
- [ ] Features: Filtering, Sorting, Grouping, Search, Column configuration.
- [x] Deliverable: `docs/domain/views-and-layouts.md`

## Phase 7 — Metadata Engine
- [x] Database: `tags`, `entity_tags`, (future: custom_fields, entity_properties).
- [x] Features: Tags, Scheduling, Assignments, Due dates, Priorities, Statuses.
- [x] Deliverable: `docs/domain/metadata.md`

## Phase 8 — Query Engine
- [x] Backend: Dynamic query builder, Filtering, Sorting, Cursor pagination, Search.
- [x] Frontend: Advanced filters, Search Builder, Saved Queries.
- [x] Deliverable: `docs/backend/query-engine.md`

## Phase 9 — Rule Engine ⭐⭐⭐
- [x] Deterministic rules on metadata (Overdue, Blocked, No Owner, Dependency Cycles, etc.).
- [x] Deliverable: `docs/domain/rule-engine.md`

## Phase 10 — Health Engine ⭐⭐⭐
- [x] Consumes Entities, Metadata, Relationships, Rules.
- [x] Produces Health Score, Risk Score, Activity Score, Completion, Project Status.
- [x] Deliverable: `docs/domain/health-engine.md`

## Phase 11 — Audit & Activity ⭐⭐⭐
- [x] Database: `audit_logs`, `activity_logs`.
- [x] Features: Entity history, Project history, Restore, Timeline.
- [x] Deliverable: `docs/domain/audit.md`

## Phase 12 — Notification System
- [ ] Database: `notifications`, `notification_preferences`.
- [ ] Features: Reminders, Mentions, Assignments, Deadlines, Digest.
- [ ] Deliverable: `docs/domain/notifications.md`

## Phase 13 — Secretary Integration ⭐⭐⭐⭐⭐
- [ ] AI performs Capture, Extraction, Summaries, QA, Suggestions.
- [ ] AI writes through Entity, Relationship, and Metadata Services.
- [ ] **ACTIVE MVP DEVELOPMENT STOPS HERE.**
- [ ] Deliverable: `docs/ai/digital-secretary.md`

---
## Post-MVP Expansion

## Phase 14 — Graph Explorer
- [ ] Features: Graph View, Node Explorer, Dependency Chains, Impact Analysis.
- [ ] Deliverable: `docs/domain/graph.md`

## Phase 15 — Search
- [ ] Initially PG Full Text Search, later Semantic Search/Embeddings.
- [ ] Deliverable: `docs/backend/search.md`

## Phase 16 — Attachments
- [ ] Database: `files`, `entity_files`.
- [ ] Features: Storage abstraction, Versioning, Preview.
- [ ] Deliverable: `docs/domain/files.md`

## Phase 17 — Automation
- [ ] Triggers, Actions, Scheduled Jobs, Workflows.
- [ ] Deliverable: `docs/domain/automation.md`

## Phase 18 — Collaboration
- [ ] Comments, Presence, Live editing, Conflict resolution, Entity locking.
- [ ] Deliverable: `docs/domain/collaboration.md`

## Phase 19 — Integrations
- [ ] GitHub, GitLab, Slack, Discord, Google Drive, Linear, Jira.
- [ ] Deliverable: `docs/integrations/overview.md`

## Phase 20 — Enterprise
- [ ] SSO, SCIM, Advanced Permissions, Compliance, Advanced Audit.
- [ ] Deliverable: `docs/enterprise/overview.md`
