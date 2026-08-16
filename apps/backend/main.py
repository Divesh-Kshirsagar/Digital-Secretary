from fastapi import FastAPI
from contextlib import asynccontextmanager

from core.database import engine
from core.schemas import StandardResponse
from core.admin import setup_admin
from features.users.router import router as users_router
from features.auth.router import router as auth_router
from features.billing.router import router as billing_router
from features.organizations.router import router as organizations_router
from features.projects.router import router as projects_router
from features.contexts.router import router as contexts_router
from features.entities.router import router as entities_router
from features.relationships.router import router as relationships_router
from features.views.router import router as views_router
from features.tags.router import router as tags_router
from features.health.router import router as health_router
from features.audit.router import router as audit_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="Digital Secretary API",
    description="Backend API for Digital Secretary",
    version="0.1.0",
    lifespan=lifespan,
)

# Set up SQLAdmin
setup_admin(app, engine)

# Mount Feature Routers
app.include_router(users_router)
app.include_router(auth_router, prefix="/api/v1")
app.include_router(organizations_router)
app.include_router(billing_router)
app.include_router(projects_router)
app.include_router(contexts_router)
app.include_router(entities_router)
app.include_router(relationships_router)
app.include_router(views_router)
app.include_router(tags_router)
app.include_router(health_router)
app.include_router(audit_router)


# Health Endpoints
@app.get("/health", response_model=StandardResponse[str], tags=["Health"])
async def health_check():
    return StandardResponse(data="OK")


@app.get("/ready", response_model=StandardResponse[str], tags=["Health"])
async def readiness_check():
    return StandardResponse(data="Ready")


@app.get("/live", response_model=StandardResponse[str], tags=["Health"])
async def liveness_check():
    return StandardResponse(data="Live")
