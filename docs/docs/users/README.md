# User System Architecture

## Philosophy

A user is **not** directly associated with projects.

The ownership hierarchy should always be:

```
User
    │
belongs_to
    │
Organization
    │
owns
    │
Project
    │
contains
    │
Entities
```

Even if an individual signs up without inviting anyone else, we automatically create a personal organization.

For example:

```
Divesh

↓

Organization

"Divesh's Workspace"

↓

Projects
```

This avoids introducing a second ownership model later.

---

# Core Entities

## User

Represents an authenticated person.

Since the backend is the source of truth, user requirements are separated into categories:

### 1. Identity
This is the minimum information that defines a user.
- **id**: UUIDv7 (Never changes)
- **name**: Displayed throughout the application (e.g., "Divesh Sharma")
- **email**: Unique across the application. Used for login, invitations, and notifications
- **avatar_url**: Optional. Obtained from Google, GitHub, or uploaded later
- **status**: States include `ACTIVE`, `PENDING`, `SUSPENDED`, `DELETED`

### 2. Authentication
Authentication remains completely separate from the user profile, managed by Better Auth.
Authentication concerns (Sessions, OAuth, Passwords, Refresh tokens, Email verification) are not duplicated here.
```
Current User -> Authenticated?
```

### 3. Organization Membership
A user may belong to many organizations.
```
User -> Organization Member -> Organization
```
Membership defines Role, Join date, and Status.

### 4. Permissions
Permissions are not stored on the user.
```
Role -> Permissions -> Allowed Actions
```
Example: `Admin` -> `project.create`, `task.delete`, `organization.manage`

### 5. Preferences
All personal preferences belong here, separate from authorization:
- `theme`, `language`, `timezone`, `date_format`, `time_format`, `start_week_on`, `default_project`, `default_organization`

### 6. Notifications
A user controls how they receive notifications. Store these separately from the user table.
Examples: Email, Browser, Desktop, Reminder, Mention, Assignment, AI Suggestions.

### 7. AI Preferences
Users should control AI behavior.
Examples: Enable AI, Preferred Model, Auto Suggestions, Response Length, Creativity.

### 8. API Access (Future)
Users may create `API Keys`, `Personal Tokens`, `Webhooks`. These are separate entities.

### 9. Activity
Useful for administration (monitoring and security).
Examples: `Last Login`, `Last Active`, `Last IP`, `Device Count`.

### 10. Audit Information
Every action performed by a user must be traceable. This belongs in an `AuditLog` table.
Examples: Created Task, Deleted Note, Updated Requirement, Changed Subscription, Invited Member.

### User Table Schema
The `User` entity remains minimal:
```text
User

id
name
email
avatar_url
status
default_organization_id
created_at
updated_at

# Onboarding State
onboarding_completed
onboarding_step
completed_at
```

### Related Tables
Instead of a single large `users` table, the domain is modeled as:
```text
User
│
├── UserPreference
├── UserNotificationPreference
├── OrganizationMember
├── Session (Better Auth)
├── Account (Better Auth)
├── Verification (Better Auth)
├── APIKey (Future)
├── AuditLog
└── UserActivity
```

---

## Organization

Everything belongs to an organization.

```
Organization

id
name
slug

owner_id

created_at
updated_at

status
```

Future capabilities:

- Teams
- Departments
- Enterprise accounts
- SSO
- Multiple owners
- Shared billing

No redesign required.

---

## Organization Member

Many-to-many table.

```
OrganizationMember

organization_id

user_id

role

joined_at

invited_by

status
```

Possible roles:

```
Owner

Admin

Member

Viewer
```

Nothing more for MVP.

---

# Project Ownership

Projects belong to organizations.

Never directly to users.

```
Organization

↓

Project

↓

Entity
```

This makes collaboration trivial later.

---

# Authentication

Already decided:

```
Better Auth

↓

JWT

↓

FastAPI

↓

Authorization
```

The frontend never decides whether a user is allowed to perform an action. Authentication and authorization are enforced by the backend.

---

# Authorization

Every request follows this sequence.

```
JWT

↓

Validate Session

↓

Load User

↓

Load Organization

↓

Check Membership

↓

Check Permission

↓

Execute Action
```

The frontend never bypasses this process.

---

# Permissions

Permissions should be capability-based rather than page-based.

Example:

```
project.read

project.update

project.delete

entity.create

entity.update

entity.delete

billing.manage

organization.manage
```

Roles are simply collections of permissions.

Example:

```
Owner

↓

Everything

Admin

↓

Most permissions

Member

↓

Project work

Viewer

↓

Read only
```

This makes future customization easy.

---

# Billing Architecture

Billing belongs to organizations.

Never users.

```
Organization

↓

Subscription

↓

Plan

↓

Features
```

---

## Plan

Represents the commercial offering.

```
Free

Pro

Business

Enterprise
```

Contains:

```
id

name

price

billing_interval

active
```

---

## Subscription

```
Subscription

organization_id

plan_id

status

starts_at

ends_at

renews_at

provider_subscription_id
```

The provider (for example Stripe) is only an implementation detail.

Your application remains the source of truth for subscription state.

---

## Feature Entitlements

Avoid scattering checks like:

```
if plan == "pro"
```

Instead:

```
Plan

↓

Features

↓

Permission Check
```

Example:

```
Free

Projects: 3

AI Requests: 100

Members: 2

Storage: 0GB
```

```
Pro

Unlimited Projects

Unlimited AI

Unlimited Members
```

---

Database

```
Feature

id

key

name
```

```
PlanFeature

plan_id

feature_key

limit
```

Examples:

```
projects.max

ai.requests.month

organization.members.max

api.enabled
```

This makes new plans configurable without code changes.

---

# Billing Flow

```
Frontend

↓

Checkout

↓

Payment Provider

↓

Webhook

↓

FastAPI

↓

Update Subscription

↓

Update Entitlements
```

Only webhooks change billing state.

Never trust the frontend.

---

# Frontend Billing

The frontend never determines plan access.

Instead it requests:

```
GET /me

↓

{
    organization,

    subscription,

    entitlements
}
```

Example:

```
{
    "projects.max": 10,

    "projects.used": 7,

    "ai.requests.remaining": 842
}
```

The UI simply reflects what the backend reports.

---

# SQLAdmin

An internal administration dashboard should exist.

Purpose:

- Manage users
- Manage organizations
- Manage subscriptions
- Inspect projects
- Inspect entities
- View logs
- Manage plans
- Debug issues

It should never be exposed publicly.

Recommended location:

```
/admin
```

Protected by:

```
Internal Admin

+

Separate Permission

+

IP Allow List (optional)

+

MFA (future)
```

This dashboard is for operators, not customers.

---

# Security Model

Because FastAPI is the source of truth, the frontend is considered an untrusted client. This matches the architecture you've already chosen.

Every request is validated.

```
Browser

↓

JWT

↓

FastAPI

↓

Authorization

↓

Validation

↓

Business Rules

↓

Database
```

The browser can request actions.

Only the backend decides whether they happen.

---

# Protecting the Backend

The frontend should never send:

- Organization IDs to trust ownership
- User roles to trust permissions
- Subscription information
- Feature flags
- Billing state

Instead:

```
JWT

↓

Backend loads User

↓

Backend loads Organization

↓

Backend loads Membership

↓

Backend loads Subscription

↓

Backend loads Entitlements

↓

Execute Request
```

Everything is derived from trusted database state.

---

# Validation Layers

Every endpoint should perform validation in this order:

```
1. Authentication
        ↓
2. Organization Membership
        ↓
3. Permission Check
        ↓
4. Subscription Entitlement
        ↓
5. Business Validation
        ↓
6. Database Operation
```

For example, creating a project would check:

- Is the JWT valid?
- Is the user a member of the organization?
- Does the user have `project.create`?
- Has the organization reached its project limit?
- Does the project data satisfy validation rules?
- Only then insert the project.

---

# Future Organization Features

By using organizations as the root, the architecture naturally supports future additions without redesign:

- Team workspaces
- Multiple organizations per user
- Organization switching
- Invitations
- Custom roles
- Audit logs
- Enterprise SSO
- Domain verification
- SCIM provisioning
- Multiple billing contacts
- Usage analytics
- Organization-wide AI settings
- API keys at the organization level

## One architectural change I'd recommend

There is one thing I would add that we haven't explicitly discussed yet: **an Audit Log**.

Every meaningful action should generate an immutable audit event.

```
AuditLog

id
organization_id
user_id
resource_type
resource_id
action
old_values
new_values
ip_address
user_agent
created_at
```

This is useful for:

- Undo/history features
- Security investigations
- Enterprise customers
- Billing disputes
- Compliance
- Debugging

It is much easier to add from day one than to retrofit later, because every write path can emit audit events consistently. It also aligns well with your philosophy that the backend is the authoritative source of truth.

---

# API Reference

The following endpoints manage User Identity and Authentication in the system.

## Auth Endpoints (`/api/v1/auth`)

### 1. Register User
- **POST** `/api/v1/auth/register`
- **Description**: Creates a new user with an email and password identity. Sends a verification email.
- **Request Body**:
  ```json
  {
    "name": "User Name",
    "email": "user@example.com",
    "password": "SecurePassword123!"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "Registration successful. Please check your email to verify."
  }
  ```

### 2. Login
- **POST** `/api/v1/auth/login`
- **Description**: Authenticates a user and establishes a session. Sets `HttpOnly` cookies (`access_token`, `refresh_token`).
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "SecurePassword123!"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "Login successful"
  }
  ```

### 3. Forgot Password
- **POST** `/api/v1/auth/forgot-password`
- **Description**: Requests a password reset link to be sent to the user's email.
- **Request Body**:
  ```json
  {
    "email": "user@example.com"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "If that email exists, a password reset link has been sent."
  }
  ```

### 4. Reset Password
- **POST** `/api/v1/auth/reset-password`
- **Description**: Submits a new password using a token received via email.
- **Request Body**:
  ```json
  {
    "token": "token-received-in-email",
    "new_password": "NewSecurePassword123!"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "Password successfully reset."
  }
  ```

### 5. Verify Email
- **POST** `/api/v1/auth/verify-email`
- **Description**: Verifies a user's email address using a token.
- **Request Body**:
  ```json
  {
    "token": "token-received-in-email"
  }
  ```
- **Response** (200 OK):
  ```json
  {
    "message": "Email successfully verified."
  }
  ```

## Users Endpoints (`/api/v1/users`)

### 1. Get Current User
- **GET** `/api/v1/users/me`
- **Description**: Returns the profile information for the currently authenticated user based on session context.
- **Response** (200 OK):
  ```json
  {
    "data": {
      "id": "019f7e8b-dbfb-71a6-9f53-07b53e0f4339",
      "name": "User Name",
      "email": "user@example.com",
      "avatar_url": null,
      "status": "ACTIVE",
      "default_organization_id": null,
      "onboarding_completed": false,
      "onboarding_step": 0,
      "created_at": "2026-07-20T08:03:26.586Z",
      "updated_at": "2026-07-20T08:03:26.586Z"
    },
    "error": null,
    "meta": null
  }
  ```

