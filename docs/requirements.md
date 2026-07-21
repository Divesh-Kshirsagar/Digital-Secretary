# Billing & Entitlements Module Requirements

## Acceptance Criteria
1. **Decoupled Architecture:** The system must not rely on Stripe's data model or API as the source of truth for user access. The backend database must independently track entitlements and subscriptions.
2. **Domain Boundaries:** The billing module must exclusively handle Plans, Customers, Subscriptions, Features, Entitlements, and Invoice metadata. It must not handle Authentication, general Permissions, or Organizations.
3. **Plan Configuration:** Plans (e.g., Free, Pro) and their associated features and limits must be stable and version-controlled.
4. **Subscription Status Tracking:** Subscriptions must track standard statuses (e.g., ACTIVE, TRIALING, PAST_DUE, CANCELED, INCOMPLETE) and trial periods, syncing state via webhook events from the payment provider.
5. **Feature Entitlements:** Premium capabilities (e.g., AI Chat, Projects) must be defined as independent "Features" and linked to Plans via "PlanFeatures" with quantitative limits where applicable. The backend must expose an `/entitlements` (or similar) endpoint indicating enabled features and usage limits for the current user.
6. **Frontend Authorization & UX:**
   - The UI must use a centralized `BillingProvider` (or equivalent Access Layer) to fetch and derive entitlements on startup via TanStack Query.
   - Access control must be enforced via declarative UI components (`<FeatureGuard>`, `<LimitGuard>`, etc.).
   - When a user lacks access or hits a limit, the UI must present structured upgrade prompts (e.g., an Upgrade Dialog) rather than generic `403` errors or hidden navigation elements.
7. **Checkout & Portal Flows:** Subscriptions, upgrades, and billing management must be handled securely via hosted Stripe Checkout and Stripe Billing Portal sessions initiated by the backend.
8. **Webhook Synchronization:** A dedicated webhook handler must securely verify payment provider signatures and process specific lifecycle events (`checkout.session.completed`, `customer.subscription.*`, `invoice.payment_*`) to sync status to the local database.
