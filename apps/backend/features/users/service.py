import uuid
from typing import Optional
from .repository import UserRepository
from .models import User

class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo
        
    async def get_user(self, user_id: uuid.UUID) -> Optional[User]:
        return await self.repo.get_user_by_id(user_id)
