# 0001: Backend Standards and Best Practices

**Status:** Accepted
**Date:** 2026-07-19

## Decision

The backend will strictly adhere to the following 25 architectural standards to ensure maintainability, security, and scalability.

1. **Separate Configuration by Environment:** Never hardcode configuration. Use `.env.development`, `.env.test`, `.env.production`.
2. **Use UUIDv7 Everywhere:** No auto-increment or UUIDv4. Use UUIDv7 for all entities (sortable and globally unique).
3. **Soft Deletes:** Use `deleted_at` or `is_deleted` instead of deleting records.
4. **Audit Log:** Every write operation (User -> API -> Logic -> DB) must be recorded in an Audit Log.
5. **Standard API Responses:** Always return `{ "data": ..., "meta": ..., "errors": ... }`.
6. **Pagination Everywhere:** Never return entire tables. Use pagination parameters for list endpoints.
7. **Cursor Pagination:** Prefer cursor pagination over offsets, utilizing the sortability of UUIDv7.
8. **Central Permission Engine:** Abstract role/permission checks into a central service (e.g., `permission_service.can(user, "project.update")`).
9. **Service Layer:** Routers should be tiny. Data flow: Router -> Service -> Repository -> Database. No SQL in routers.
10. **Repository Layer:** Abstract SQLAlchemy calls into repositories (`UserRepository`, etc.) to facilitate testing.
11. **Typed Enums:** Use Enums for statuses, roles, types, contexts, etc. No magic strings.
12. **No Business Logic in React:** React only displays, collects input, sends to API, and renders responses. The backend is the source of truth.
13. **Structured Logging:** Use structured logging (INFO, ERROR). Never use `print()`.
14. **Request IDs:** Inject `X-Request-ID` into every request and include it in logs.
15. **Health Endpoints:** Implement `/health`, `/ready`, `/live` endpoints.
16. **Rate Limiting:** Protect sensitive endpoints (Login, AI, Search, Invitations) from abuse.
17. **Version Your API:** Use `/api/v1/...` for routing.
18. **Database Constraints:** Rely on DB constraints (Unique, FKs, Indexes, Check constraints) instead of just Python validation.
19. **Feature Flags:** Use feature flags for environment-based logic instead of checking `if ENV == "production"`.
20. **Seed Script:** Maintain a seed script (`make seed` or `uv run seed.py`) for creating demo data.
21. **File Storage Abstraction:** Abstract storage logic behind a Storage Service (Local, S3, R2).
22. **Notification Abstraction:** Abstract notifications (Email, Slack) behind a Notification Service.
23. **AI Provider Abstraction:** Abstract AI calls behind an AI Service (so switching between OpenAI/Anthropic is config-based).
24. **Don't Over-Abstract Early:** Avoid DDD aggregates, CQRS, event sourcing, or microservices initially. Keep the architecture intentionally simple.
25. **Platform (Core) Module:** The `core/` module is strictly for cross-cutting infrastructure (config, db, security, logging, pagination, exceptions). Business logic stays in `features/`.
