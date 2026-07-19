# Digital Secretary

Digital Secretary is a knowledge-management layer for software projects.

It is not intended to replace project management tools or take ownership away from the user. The user manages the project; the application manages the project’s knowledge.

The product is responsible for capturing, organizing, remembering, monitoring, retrieving, and coordinating project information. It should be deterministic by default and use AI only when reasoning, extraction, summarization, or suggestion is actually required.

## Product principles

The system should stay predictable, simple, maintainable, low cost, and easy to extend.

That means the MVP avoids unnecessary infrastructure and keeps business rules in one place. FastAPI is the source of truth for application behavior. React should remain a thin client for presentation and interaction, not a second business-logic layer.

## Architecture

The initial architecture is intentionally direct:

```text
React
  ↓
FastAPI
  ↓
PostgreSQL on Neon
  ↓
Redis, only if future scale requires it
```

FastAPI owns authorization, validation, orchestration, project rules, metadata updates, and persistence. PostgreSQL stores the application’s structured data, relationships, metadata, and normalized Markdown content.

## Frontend

The frontend stack is:

- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- TanStack Query
- Zustand
- React Hook Form
- Zod
- React Router
- TipTap
- React Markdown

TanStack Query owns server state such as projects, tasks, notes, contexts, entities, and relationships. It is responsible for caching, refetching, optimistic updates, loading states, and stale data handling.

Zustand is limited to UI state: sidebar visibility, selected entity, dialogs, filters, editor UI, theme state, and similar client-only concerns. Server data should not be duplicated in Zustand.

Forms should use React Hook Form with Zod schemas so validation is shared, explicit, and reusable.

## Backend

The backend stack is:

- FastAPI
- SQLAlchemy
- Alembic
- Pydantic
- uv
- Ruff
- Pyright

The backend is organized by feature rather than by technical layer:

```text
app/
  auth/
  projects/
  entities/
  relationships/
  search/
  rules/
  ai/
  workers/
  shared/
```

This keeps related routes, models, schemas, services, and tests close to the domain they support.

## Data model

Projects are built from entities. Candidate entity types include:

- Task
- Requirement
- Note
- Meeting Note
- Decision
- Risk
- Reference

Entities are the primary knowledge blocks. Each entity has structured metadata in the database and Markdown content for documentation.

Use UUIDv7 for identifiers where practical. They are globally unique, sortable, and suitable for future collaboration or sync workflows.

## Relationships

Relationships are first-class records, stored separately from entity content.

Examples include:

- `depends_on`
- `implements`
- `references`
- `mentions`
- `affects`
- `related_to`

Relationships should be queryable and maintained explicitly rather than hidden inside prose.

## Contexts

The application uses one flexible concept, `Context`, instead of separate models for sprint, phase, module, version, client, or similar grouping systems.

Examples:

- Planning
- Authentication
- v2
- Client ABC

Entities can belong to one or more contexts. This gives the product a simple organizing primitive without multiplying concepts too early.

## Content storage

Entity content is stored as normalized Markdown.

Supported content includes headings, paragraphs, lists, checklists, tables, code blocks, quotes, and links. Images, attachments, and rich media are intentionally outside the v1 scope.

Markdown stores documentation only. Metadata belongs in the database, including title, owner, contexts, status, due date, reminders, health, and relationships.

The backend should normalize Markdown before saving so formatting remains consistent, diffs stay deterministic, parsing is easier, and rendering is clean.

## Database

The selected database is Neon PostgreSQL.

Reasons:

- Managed PostgreSQL
- pgvector support
- Backups
- Branching
- Strong Python ecosystem

Everything in the MVP should be stored in PostgreSQL unless there is a concrete reason to introduce another persistence layer.

## Authentication

Authentication uses Better Auth.

The decision favors control and portability: Better Auth works with Neon, supports Google and GitHub OAuth, stores data in the application database, avoids vendor lock-in, and does not add a recurring managed-auth cost.

FastAPI remains responsible for authorization and JWT verification.

## AI usage

AI is an assistant, not the system of record.

Use AI for:

- Extracting structured information from free-form input
- Answering questions
- Summarizing notes, meetings, or activity
- Suggesting next actions

Do not use AI as a continuous background monitor. Project monitoring should be driven by deterministic rules and metadata.

## Background processing

The MVP does not need Celery, Redis workers, queues, or background AI agents.

Background jobs should only process metadata:

- Reminders
- Stale work detection
- Notifications
- Cleanup
- Statistics
- Health recalculation

For the initial version, use a simple Python scheduler such as APScheduler or an equivalent approach.

The expected workflow is:

```text
Read database
  ↓
Update metadata
  ↓
Send notification if needed
  ↓
Sleep until next run
```

If scale requires it later, the architecture can evolve from FastAPI plus scheduled Python jobs to Redis-backed workers, and eventually to Redis Streams or distributed workers. That should be a measured migration, not an MVP default.

## Deployment

Planned deployment targets:

- Frontend: Cloudflare Pages
- Backend: VPS with Docker
- Database: Neon PostgreSQL
- Authentication: Better Auth

## Frontend folder structure

The frontend should also use feature-first organization:

```text
src/
  features/
    project/
    task/
    note/
    graph/
  components/
  hooks/
  lib/
  stores/
  types/
```

Shared UI and utilities can live outside feature folders, but domain behavior should stay near the feature that owns it.

## Explicitly deferred

The MVP intentionally excludes:

- File storage
- Image uploads
- Rich media
- Whiteboards
- Collaborative editing
- Multiple databases
- Neo4j
- Elasticsearch
- Dedicated vector databases
- Kafka
- RabbitMQ
- Celery
- Redis workers
- AI background agents
- Microservices
- Multiple programming languages

These can be introduced later if a real product or scale requirement justifies the added complexity.

## Architectural rules

1. FastAPI is the source of truth for business logic.
2. React is a thin client focused on presentation and interaction.
3. PostgreSQL stores structured data, metadata, relationships, and Markdown content.
4. Better Auth provides authentication while keeping user data in the application-controlled database.
5. Markdown stores content only; metadata lives in database fields.
6. Rules and metadata drive project monitoring.
7. AI is invoked only for tasks that require reasoning.
8. Background processing remains simple until scale requires workers.
9. Frontend and backend code should be organized by feature, not generic layers.
