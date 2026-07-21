# Billing & Entitlements Module Requirements

## Acceptance Criteria
1. **Decoupled Architecture:** The system must not rely on external payment providers (like Stripe) as the source of truth for user access. The backend database must independently track entitlements and subscriptions. Stripe integration is deferred.
2. **Database-Driven Plans:** Plans (e.g., Free, Pro) must be stored in the database (`billing_plans`), not as static code configuration, allowing for dynamic additions and modifications.
3. **Domain Boundaries & Expanded Entities:** The billing module must exclusively handle Plans, Customers, Subscriptions, Features, and PlanFeatures. Entities must be fully expanded with standard fields (e.g., `price_monthly`, `slug`, `current_period_end`).
4. **Admin Approval Flow:** For the MVP, external checkouts and webhooks are excluded. Subscriptions must be manually assigned and approved by administrators via the SQLAdmin panel.
5. **Feature Entitlements:** Premium capabilities (e.g., AI Chat, Projects) must be defined as independent "Features" and linked to Plans via "PlanFeatures" with quantitative limits where applicable.
6. **Backend Protection (Security Priority):** The backend is the absolute source of truth. Every protected endpoint must cryptographically/securely verify feature entitlements (`EntitlementService`) before resource execution, ensuring resilience against unauthorized access.
7. **Frontend Authorization & UX:**
   - The UI must use a centralized `BillingProvider` (or equivalent Access Layer) to fetch and derive entitlements on startup via TanStack Query.
   - Access control must be enforced via declarative UI components (`<FeatureGuard>`, `<LimitGuard>`).
   - When a user lacks access or hits a limit, the UI must present structured upgrade prompts (e.g., Request Upgrade Dialog) rather than generic `403` errors.
