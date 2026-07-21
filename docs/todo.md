# Project TODOs

## Billing Domain
- [x] 1. Define the billing domain models with expanded fields (Plans stored in DB).
- [x] 2. Create database schema and Alembic migrations.
- [x] 3. Build robust repositories and highly secure Entitlement services.
- [x] 4. Implement SQLAdmin views for manual plan approval and subscription assignment.
- [ ] 5. Implement read APIs (`/plans`, `/subscription`, `/entitlements`).
- [ ] 6. Build the backend authorization guards to strictly enforce features.
- [ ] 7. Build the Billing settings page and Request Upgrade flow.
- [ ] 8. Enforce frontend UI entitlements using `BillingProvider`, `FeatureGuard`, and `LimitGuard`.
- [ ] 9. Setup rigorous automated testing for entitlement boundaries.

## Future Features
- [ ] Build out the backend `Organization` models (including schema, repo, service, and router).
- [ ] Implement multi-tenant workspace switching UI on the frontend for navigating between different organizations.
