# Billing and Entitlements Architecture

## Context and Philosophy

The billing module represents a core part of the application. The philosophy is to decouple the application from payment providers entirely. The application backend remains the source of truth for all entitlements.

For the MVP, we are intentionally deferring any external payment provider (e.g., Stripe) integration. Subscriptions and plan assignments will be managed and approved manually by system administrators via the SQLAdmin panel. This allows us to focus entirely on building a highly secure, resilient backend entitlement layer and front-end protection system without the distraction of third-party webhooks and checkouts.

The billing module is responsible for:
- Plans
- Subscriptions
- Customer records
- Feature entitlements
- Usage tracking (future)
- Admin-based approval workflows

It is **not** responsible for Authentication, Permissions, Organizations, or Projects.

## Domain Model (Expanded Fields)

The billing domain consists of five primary entities (Invoice and Payment are deferred):

### 1. Plan
Represents what is sold. Must be defined in the database to allow dynamic creation of new plans.
- `id`: UUID (Primary Key)
- `name`: String (e.g., Free, Pro)
- `slug`: String (Unique identifier, e.g., `free`, `pro`)
- `description`: Text
- `price_monthly`: Integer (Stored in cents)
- `price_yearly`: Integer (Stored in cents)
- `currency`: String (e.g., `USD`, `INR`)
- `is_active`: Boolean
- `created_at`: DateTime
- `updated_at`: DateTime

### 2. Customer
Represents the application's billing customer (links user/organization to billing profile).
- `id`: UUID (Primary Key)
- `user_id`: UUID (Foreign Key to User)
- `organization_id`: UUID (Nullable, for future B2B)
- `email`: String
- `created_at`: DateTime
- `updated_at`: DateTime

### 3. Subscription
The central table linking customer, plan, and status.
- `id`: UUID (Primary Key)
- `customer_id`: UUID (Foreign Key to Customer)
- `plan_id`: UUID (Foreign Key to Plan)
- `status`: Enum (TRIALING, ACTIVE, PAST_DUE, CANCELED, INCOMPLETE)
- `trial_start`: DateTime (Nullable)
- `trial_end`: DateTime (Nullable)
- `current_period_start`: DateTime
- `current_period_end`: DateTime
- `created_at`: DateTime
- `updated_at`: DateTime

### 4. Feature
Represents individual capabilities (e.g., `projects`, `ai_chat`, `api`). 
- `id`: UUID (Primary Key)
- `name`: String
- `slug`: String (Unique, e.g., `ai_chat`)
- `description`: Text

### 5. PlanFeature
Maps plans to features with associated limits.
- `id`: UUID (Primary Key)
- `plan_id`: UUID (Foreign Key to Plan)
- `feature_id`: UUID (Foreign Key to Feature)
- `limit`: Integer (e.g., 5 for projects, -1 for unlimited)
- `enabled`: Boolean

## Backend Security and Entitlement Architecture

The backend is the absolute source of truth. Security and resilience are the highest priorities.

### Entitlement Layer Security
1. **API Protection:** Every protected FastAPI route must depend on an entitlement check (`EntitlementService.can_consume(customer, feature_slug)`), not just a static plan check.
2. **Limit Enforcement:** The backend must atomically check and decrement usage limits (if applicable) before granting access to resources.
3. **Database Integrity:** Foreign keys and constraints must be strictly enforced.
4. **Admin Approval Flow:** Since external payment providers are deferred, the SQLAdmin panel acts as the authoritative interface for upgrading users. The `AdminService` will handle creating active subscriptions securely.

```text
features/billing/
    api/
    service.py (BillingService, PlanService, EntitlementService)
    repository.py
    models.py
    schemas.py
    permissions.py
    admin.py (SQLAdmin views for Plan, Subscription, Customer)
```

## Frontend Architecture

The frontend billing logic uses server state (TanStack Query) and relies heavily on a centralized Entitlement Layer, eliminating the need to scatter permission checks across the UI.

### Folder Structure
```text
src/features/billing/
    api/        # API calls (billing, entitlements)
    components/ # Reusable UI (CurrentPlanCard, StatusBadge, FeatureGuard, etc.)
    hooks/      # usePlans, useSubscription, useEntitlements, etc.
    pages/      # Pricing, Billing Settings, Upgrade Request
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

1. Define the billing domain (plans, features, subscriptions, customers, plan-features) with expanded fields.
2. Create database schema and Alembic migrations ensuring Plans are stored in the DB.
3. Build robust repositories and secure Entitlement services.
4. Implement SQLAdmin views for manual plan approval and subscription assignment.
5. Implement read APIs (`/plans`, `/subscription`, `/entitlements`).
6. Build the backend authorization guards based on features.
7. Build the Billing settings page and Request Upgrade flow.
8. Enforce frontend UI entitlements using `BillingProvider`, `FeatureGuard`, and `LimitGuard`.
9. Setup rigorous automated testing for entitlement boundaries.
