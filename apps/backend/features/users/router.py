from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
from core.database import get_db
from core.schemas import StandardResponse
from .schemas import UserRead
from .repository import UserRepository
from .service import UserService
from features.auth.dependencies import get_current_user
from .models import User

# Versioning built into the router prefix
router = APIRouter(prefix="/api/v1/users", tags=["Users"])

def get_user_service(session: AsyncSession = Depends(get_db)) -> UserService:
    repo = UserRepository(session)
    return UserService(repo)

@router.get("/me", response_model=StandardResponse[UserRead])
async def get_me(current_user: User = Depends(get_current_user)):
    return StandardResponse(data=UserRead.model_validate(current_user))
