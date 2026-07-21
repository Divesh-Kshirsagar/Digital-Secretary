# Phase 1 — Organization Foundation

## Overview

Organizations are the top-level multi-tenant boundary in Digital Secretary. All projects, members, and data belong to exactly one organization. A user may belong to multiple organizations and switch between them in the UI.

## Database Schema

### `organizations`

| Column | Type | Notes |
|---|---|---|
| `id` | UUID (v7) | PK |
| `name` | VARCHAR(255) | NOT NULL |
| `slug` | VARCHAR(255) | UNIQUE, INDEX |
| `description` | TEXT | nullable |
| `logo_url` | VARCHAR(512) | nullable |
| `owner_id` | UUID | FK → users.id (RESTRICT) |
| `is_deleted` | BOOL | Soft delete flag |
| `deleted_at` | TIMESTAMPTZ | nullable |
| `deleted_by` | UUID | nullable |
| `created_at` | TIMESTAMPTZ | auto |
| `updated_at` | TIMESTAMPTZ | auto |

### `organization_members`

| Column | Type | Notes |
|---|---|---|
| `id` | UUID (v7) | PK |
| `org_id` | UUID | FK → organizations.id (CASCADE) |
| `user_id` | UUID | FK → users.id (CASCADE) |
| `role` | ENUM | `owner`, `admin`, `member` |
| UNIQUE | `(org_id, user_id)` | one membership per user per org |

### `organization_invites`

| Column | Type | Notes |
|---|---|---|
| `id` | UUID (v7) | PK |
| `org_id` | UUID | FK → organizations.id (CASCADE) |
| `email` | VARCHAR(255) | invitee email |
| `role` | ENUM | role to grant on accept |
| `invited_by` | UUID | FK → users.id (SET NULL) |
| `token` | VARCHAR(512) | UNIQUE, secure random |
| `status` | ENUM | `pending`, `accepted`, `declined`, `expired` |
| `expires_at` | VARCHAR | nullable — NULL = never expires |

## Role Permissions

| Action | Owner | Admin | Member |
|---|---|---|---|
| View org | ✓ | ✓ | ✓ |
| Edit org details | ✓ | ✓ | — |
| Delete org | ✓ | — | — |
| View members | ✓ | ✓ | ✓ |
| Invite members | ✓ | ✓ | — |
| Change member role | ✓ | ✓* | — |
| Remove members | ✓ | ✓ | — |
| View invites | ✓ | ✓ | — |

*Admins cannot change the owner's role or promote to owner.

## Backend Structure

```
features/organizations/
  __init__.py        # Module init
  models.py          # Organization, OrganizationMember, OrganizationInvite
  schemas.py         # Pydantic: Create, Update, Read, WithRole, InviteCreate, InviteRead
  repository.py      # All SQLAlchemy queries (data access only)
  service.py         # Business logic: slug gen, permission guards, invite lifecycle
  router.py          # FastAPI routes → service only (thin)
  admin.py           # SQLAdmin views
```

## API Routes

| Method | Path | Auth | Notes |
|---|---|---|---|
| POST | `/api/v1/organizations` | User | Create org, user becomes owner |
| GET | `/api/v1/organizations` | User | List orgs user belongs to |
| GET | `/api/v1/organizations/{org_id}` | Member | Get org details |
| PATCH | `/api/v1/organizations/{org_id}` | Owner/Admin | Update name/description |
| DELETE | `/api/v1/organizations/{org_id}` | Owner | Soft delete |
| GET | `/api/v1/organizations/{org_id}/members` | Member | List members |
| PATCH | `/api/v1/organizations/{org_id}/members/{user_id}/role` | Owner/Admin | Change role |
| DELETE | `/api/v1/organizations/{org_id}/members/{user_id}` | Owner/Admin | Remove member |
| POST | `/api/v1/organizations/{org_id}/members/invite` | Owner/Admin | Send invite |
| GET | `/api/v1/organizations/{org_id}/invites` | Owner/Admin | List invites |
| POST | `/api/v1/organizations/invites/{token}/accept` | User | Accept invite |

## Frontend Structure

```
features/organizations/
  api/organizations.ts         # Typed API functions
  hooks/useOrganization.ts     # TanStack Query hooks + mutations
  store/orgStore.ts            # Zustand: activeOrgId (persisted)
  components/
    OrganizationSwitcher.tsx   # Sidebar dropdown: switch active org
    MemberList.tsx             # Role-aware member list with actions
    InviteModal.tsx            # Invite form dialog
  pages/
    OrganizationCreation.tsx   # /organizations/new
    OrganizationSettings.tsx   # /organizations/:orgId/settings
    MemberManagement.tsx       # /organizations/:orgId/members
```

## Architectural Decisions

- **Slug generation is service-layer only** — the router never calls `_slugify`. Uniqueness is handled by appending a random hex suffix if the base slug is taken.
- **Owner is always a member** — on org creation, the service immediately adds the owner to `organization_members` with role=`owner`.
- **Permission guards live in the service** — the router contains zero permission logic; `_require_role()` is called in every mutating service method.
- **Soft delete cascade** — deleting an org soft-deletes it; members and invites are preserved in the DB for audit. The `ondelete="CASCADE"` at DB level is a last-resort safety net.
- **Invite token** — `secrets.token_urlsafe(32)` (256 bits of entropy). Email is normalized to lowercase at schema validation time.
- **Active org is UI state** — the currently selected org is stored in Zustand + localStorage (`ds-active-org`), not in the backend. This is intentional: multi-org switching is a frontend concern.
- **Migration** — Alembic revision `e7d29df36e5c` (add_organizations_tables). Applied and verified.
