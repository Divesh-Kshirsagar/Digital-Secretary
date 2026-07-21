# Billing and Entitlements Architecture

## Context and Philosophy

The billing module represents a core part of the application. The philosophy is to decouple the application from the payment provider (e.g. Stripe) entirely. The application backend remains the source of truth, and the payment provider is strictly an implementation detail for processing payments.

The billing module is responsible for:
- Plans
- Subscriptions
- Customer records
- Feature entitlements
- Usage tracking (future)
- Billing portal
- Checkout
- Trials
- Invoices (metadata only)
- Webhook processing

It is **not** responsible for Authentication, Permissions, Organizations, or Projects.

## Domain Model

The billing domain consists of seven primary entities:
1. **Plan**: Represents what is sold (e.g., Free, Pro). Defined in code configuration rather than the DB if fixed.
2. **Customer**: Represents the application's billing customer (links user/organization to provider customer ID).
3. **Subscription**: The central table linking customer, plan, and status (e.g., ACTIVE, PAST_DUE).
4. **Feature**: Represents individual capabilities (e.g., `projects`, `ai_chat`, `api`). 
5. **PlanFeature**: Maps plans to features with associated limits (e.g., Pro -> Projects: Unlimited).
6. **Entitlement**: The runtime evaluation of what a customer currently has access to.
7. **Invoice**: Cached metadata only.

## Backend Architecture

Following the feature-first architecture, the billing domain will have:
```text
features/billing/
    api/
    service.py (BillingService, PlanService, EntitlementService, WebhookService)
    repository.py
    models.py
    schemas.py
    adapters/
        stripe/
    webhooks/
    permissions.py
```

### Database Tables (MVP)
- `billing_plans` (optional if stored as code)
- `billing_features`
- `billing_plan_features`
- `billing_customers`
- `billing_subscriptions`
- `billing_invoices`
- `billing_webhook_events`

Payment methods, transactions, taxes, refunds, and coupons are managed entirely by Stripe.

## Frontend Architecture

The frontend billing logic uses server state (TanStack Query) and relies heavily on a centralized Entitlement Layer, eliminating the need to scatter permission checks across the UI.

### Folder Structure
```text
src/features/billing/
    api/        # API calls (billing, checkout, portal, webhooks)
    components/ # Reusable UI (CurrentPlanCard, StatusBadge, FeatureGuard, etc.)
    hooks/      # usePlans, useSubscription, useEntitlements, etc.
    pages/      # Pricing, Billing Settings, Checkout Success/Cancel, Upgrade
    types/      # TS definitions
    utils/      # Status and pricing helpers
    routes.ts
```

### Entitlement Layer (AccessProvider / BillingProvider)
A dedicated context provider initialized at startup:
1. Fetch User -> Fetch Subscription -> Fetch Entitlements
2. Expose helper methods like `hasFeature("ai")`, `limit("projects")`, `currentPlan()`.
3. Use guard components: `<FeatureGuard>`, `<LimitGuard>`, `<SubscriptionGuard>` to wrap UI elements.
4. Integrate with route metadata to automatically protect routes based on required features.

This guarantees that the user never encounters a backend 403 error during normal navigation; instead, they are presented with an Upgrade Dialog or limited UI.

## Implementation Roadmap

1. Define the billing domain (plans, features, subscriptions, entitlements).
2. Create database schema and Alembic migrations.
3. Build repositories and services.
4. Implement read APIs (`/plans`, `/subscription`, `/features`).
5. Integrate Stripe Checkout.
6. Implement webhook verification and synchronization.
7. Build the Billing settings page.
8. Integrate the Stripe Billing Portal.
9. Enforce entitlements in the permission engine.
10. Add usage-based limits and trials (future).
