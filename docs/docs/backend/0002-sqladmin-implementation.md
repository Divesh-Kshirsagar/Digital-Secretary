# 0002-sqladmin-implementation

## Decision
We are integrating `sqladmin` into our FastAPI backend to provide a feature-rich, out-of-the-box admin panel. 

## Rationale
Building an admin panel from scratch involves significant boilerplate (CRUD interfaces, forms, tables, pagination, and sorting). `sqladmin` directly integrates with our existing SQLAlchemy models and FastAPI application, providing a high-quality user interface with minimal setup.

## Implementation Guidelines
To ensure this aligns with our strict Feature-First (Domain-Driven) architectural rules:

1. **Decentralized Model Views**: 
   - We will **not** maintain a monolithic admin file containing all `ModelView` definitions.
   - Instead, every feature domain must define its own `ModelView` configurations in its own `admin.py` file (e.g., `apps/backend/features/users/admin.py`).
   
2. **Central Registration**:
   - `apps/backend/core/admin.py` is responsible for initializing the `Admin` application object and binding it to the database engine.
   - It acts as the central hub where feature-specific `admin.py` files are imported and their views are registered (`admin.add_view()`).

3. **Authentication**:
   - The admin panel is secured using a custom `AuthenticationBackend` (`AdminAuth` in `core/admin.py`).
   - Standard users cannot access it. It strictly enforces that the user must be successfully authenticated and have the `is_superuser = True` flag on their `User` model.
   - The `AdminAuth` backend utilizes our existing credential verification logic (validating against the Auth Identity and User models).

4. **Staff Roles**:
   - An `is_staff` field has been added to the `User` model. This is currently unused but is reserved for future fine-grained role-based access control (RBAC) within the admin panel or main application.
