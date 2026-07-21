# 0001 — Organization Feature: Multi-Tenant Boundary

## Decision

Organizations are implemented as an isolated `features/organizations/` backend module + `features/organizations/` frontend module. They are the top-level multi-tenancy primitive — every project, context, and entity will be scoped under an org.

## Reason

The domain model requires a hard multi-tenant boundary. Scoping resources to organizations from the very first phase prevents retrofitting tenant isolation later, which would require migrating every existing table.

## Affected Entities / Components

### Backend
- `organizations` table (new)
- `organization_members` table (new) — explicit join table with role enum
- `organization_invites` table (new) — invite lifecycle with secure token
- `migrations/env.py` — models registered
- `core/admin.py` — admin views registered
- `main.py` — router mounted

### Frontend
- `features/organizations/api/` — typed fetch functions
- `features/organizations/hooks/` — TanStack Query integration
- `features/organizations/store/` — Zustand activeOrgId (localStorage-persisted)
- `features/organizations/components/` — OrganizationSwitcher, MemberList, InviteModal
- `features/organizations/pages/` — Creation, Settings, MemberManagement
- `App.tsx` — OrganizationSwitcher inserted in sidebar
- `main.tsx` — 3 new routes registered

## Validation

- Alembic revision `e7d29df36e5c` applied (`alembic upgrade head` ✓)
- `python -c "from features.organizations.router import router"` → Import OK
- `npx tsc --noEmit` → 0 errors

## Migration Implications

Future phases that add Projects (Phase 2) must add an `org_id` FK to the `projects` table referencing `organizations.id`. Every resource created by a user must be scoped to `current_org_id` passed from the frontend or derived from the user's active membership.
