# 0001: User Models and Features Specification

**Status:** Accepted
**Date:** 2026-07-19

## Decision

The user model will be kept minimal, focusing solely on identity. All other concerns (authentication, membership, permissions, preferences, notifications, activity, audit logs) will be separated into related entities.

## Rationale

Since the backend is the source of truth for this knowledge-centric application, separating user requirements into specific categories prevents the `User` entity from becoming a bloated monolith and makes the system easier to evolve.

## Requirements & Categories

### 1. Identity
This is the minimum information that defines a user.
- **id**: UUIDv7 (Never changes)
- **name**: Displayed throughout the application (e.g., "Divesh Sharma").
- **email**: Unique across the application. Used for login, invitations, and notifications.
- **avatar_url**: Optional. Obtained from Google, GitHub, or uploaded later.
- **status**: Instead of deleting users, we use states: `ACTIVE`, `PENDING`, `SUSPENDED`, `DELETED`.

### 2. Authentication
Authentication remains completely separate from the user profile, mostly managed by Better Auth.
The application only needs to know if the current user is authenticated.
Authentication concerns (Sessions, OAuth, Passwords, Refresh tokens, Email verification) will not be duplicated on the user model unless necessary.

### 3. Organization Membership
A user may belong to many organizations.
`User -> Organization Member -> Organization`
The membership defines the Role, Join date, and Status (not the user).

### 4. Permissions
Permissions are not stored on the user.
`Role -> Permissions -> Allowed Actions`
For example, an `Admin` role grants `project.create`, `task.delete`, and `organization.manage`.

### 5. Preferences
All personal preferences belong here, separate from authorization:
- `theme`, `language`, `timezone`, `date_format`, `time_format`, `start_week_on`, `default_project`, `default_organization`.

### 6. Notifications
A user controls how they receive notifications. Store these separately from the user table.
Examples: Email, Browser, Desktop, Reminder, Mention, Assignment, AI Suggestions.

### 7. AI Preferences
Users should control AI behavior since it's a major feature.
Examples: Enable AI, Preferred Model, Auto Suggestions, Response Length, Creativity.
This supports multiple providers in the future.

### 8. API Access (Future)
Users may create `API Keys`, `Personal Tokens`, `Webhooks`. These will be separate entities.

### 9. Activity
Useful for administration (monitoring and security).
Examples: `Last Login`, `Last Active`, `Last IP`, `Device Count`.

### 10. Audit Information
Every action performed by a user must be traceable.
Examples: Created Task, Deleted Note, Updated Requirement, Changed Subscription, Invited Member.
This belongs in an `AuditLog` table.

## User Table Schema
The `User` entity remains minimal:
```text
User
- id
- name
- email
- avatar_url
- status
- default_organization_id
- onboarding_completed
- onboarding_step
- completed_at
- created_at
- updated_at
```

## Related Tables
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

## Onboarding State
To support the structured workflow, an onboarding state is included in the user model:
- `onboarding_completed`
- `onboarding_step`
- `completed_at`

This allows resuming onboarding, showing contextual guidance, and rolling out new flows.
