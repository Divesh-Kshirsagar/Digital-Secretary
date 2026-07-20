from fastapi import FastAPI
from core.schemas import StandardResponse
from features.users.router import router as users_router
from features.auth.router import router as auth_router

app = FastAPI(title="DigitalSecretary API", version="1.0.0")

# Mount Feature Routers
app.include_router(users_router)
app.include_router(auth_router, prefix="/api/v1")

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
