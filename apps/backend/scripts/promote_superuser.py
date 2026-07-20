import asyncio
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from core.database import AsyncSessionLocal
from features.users.models import User
from sqlalchemy import select

async def promote_user(email: str):
    async with AsyncSessionLocal() as db:
        stmt = select(User).where(User.email == email)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        
        if not user:
            print(f"Error: User with email '{email}' not found.")
            sys.exit(1)
            
        user.is_superuser = True
        await db.commit()
        print(f"Success: User '{email}' has been promoted to Superuser.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: uv run python scripts/promote_superuser.py <email>")
        sys.exit(1)
    asyncio.run(promote_user(sys.argv[1]))
