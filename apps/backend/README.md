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

## Admin Panel (SQLAdmin)

We use `sqladmin` for the backend administrative interface, accessible at `/admin`. It is secured and restricted only to users with the `is_superuser` flag.

### 1. Promoting a User to Superuser
Since only superusers can log into the admin panel, you must first promote an existing user account.
Make sure you have already registered an account (e.g., via the frontend or Swagger UI). Then, run the promotion script from the `apps/backend/` directory:
```bash
uv run python scripts/promote_superuser.py your_email@example.com
```

### 2. Accessing the Panel
1. Ensure the development server is running (`uv run uvicorn main:app --reload`).
2. Navigate to [http://127.0.0.1:8000/admin](http://127.0.0.1:8000/admin).
3. Log in using the same email and password as your frontend account.

## Environment Variables

We separate configuration files:
- `.env.example`: The template containing all required variable names (committed to git).
- `.env`: The active development environment variables (ignored by git).
- `.env.test`: The test environment configuration used during automated CI/CD and local test runs.

To get started locally, copy the example:
```bash
cp .env.example .env
```

## Docker Configuration

The backend is fully containerized using a multi-stage Dockerfile powered by `uv` for minimal footprint and maximum speed.

### Building the Image
```bash
docker build -t digitalsecretary-backend .
```

### Running the Container
To run the container and mount your active `.env` file:
```bash
docker run -p 8000:8000 --env-file .env digitalsecretary-backend
```

## Testing Mail Delivery

We use **Mailpit** to catch and inspect emails locally without sending actual SMTP requests to the outside world. This guarantees safe automated testing and local debugging.

1. Start the Mailpit service via the root docker-compose file:
   ```bash
   docker compose up -d
   ```
2. Any email sent by the backend will be intercepted.
3. Open the Mailpit Web UI in your browser: [http://localhost:8025](http://localhost:8025) to view caught test emails (e.g. for registration or password resets).
