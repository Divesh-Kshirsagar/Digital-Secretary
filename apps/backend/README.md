# DigitalSecretary Backend

This is the FastAPI backend for the DigitalSecretary application.

## Development Commands

We use `uv` for lightning-fast dependency management and execution.

### Setup
Install all dependencies in the virtual environment:
```bash
uv sync
```

### Running the Server
Run the FastAPI development server with hot-reloading (runs on `http://127.0.0.1:8000` by default):
```bash
uv run uvicorn main:app --reload
```

### Database Migrations (Alembic)
Whenever you modify SQLAlchemy models in `features/*/models.py`, you must generate and apply a migration:

1. **Generate migration:**
```bash
uv run alembic revision --autogenerate -m "Add description here"
```

2. **Apply migration:**
```bash
uv run alembic upgrade head
```

### OpenAPI Schema Generation
If you need to manually dump the `openapi.json` file for the frontend to consume:
```bash
uv run python dump_openapi.py
```
*(Make sure to run this whenever the API contract changes, so the frontend stays strictly typed).*
