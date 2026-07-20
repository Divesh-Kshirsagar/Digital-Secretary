from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
from core.database import get_db
from core.schemas import StandardResponse
from .schemas import UserRead
from .repository import UserRepository
from .service import UserService

# Versioning built into the router prefix
router = APIRouter(prefix="/api/v1/users", tags=["Users"])

def get_user_service(session: AsyncSession = Depends(get_db)) -> UserService:
    repo = UserRepository(session)
    return UserService(repo)

# Mock dependency for getting current user ID (to be replaced by auth module)
async def get_current_user_id() -> uuid.UUID:
    # Stub returning a dummy UUID for now
    return uuid.uuid7()

@router.get("/me", response_model=StandardResponse[UserRead])
async def get_current_user(
    user_id: uuid.UUID = Depends(get_current_user_id),
    service: UserService = Depends(get_user_service)
):
    user = await service.get_user(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        
    return StandardResponse(data=UserRead.model_validate(user))
