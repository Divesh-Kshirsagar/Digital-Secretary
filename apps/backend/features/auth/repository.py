import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from features.users.models import User
from .models import AuthIdentity

async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    stmt = select(User).where(User.email == email)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def get_auth_identity(db: AsyncSession, provider: str, provider_user_id: str) -> AuthIdentity | None:
    stmt = select(AuthIdentity).where(
        AuthIdentity.provider == provider,
        AuthIdentity.provider_user_id == provider_user_id
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

async def create_user_with_password(
    db: AsyncSession, 
    email: str, 
    name: str, 
    hashed_password: str
) -> User:
    # 1. Create User
    new_user = User(
        email=email,
        name=name
    )
    db.add(new_user)
    await db.flush() # flush to get new_user.id
    
    # 2. Create AuthIdentity
    identity = AuthIdentity(
        user_id=new_user.id,
        provider="password",
        provider_user_id=email,
        password_hash=hashed_password
    )
    db.add(identity)
    await db.commit()
    await db.refresh(new_user)
    
    return new_user

async def update_password(db: AsyncSession, user_id: uuid.UUID, new_hashed_password: str) -> None:
    stmt = select(AuthIdentity).where(
        AuthIdentity.user_id == user_id, 
        AuthIdentity.provider == "password"
    )
    result = await db.execute(stmt)
    identity = result.scalar_one_or_none()
    
    if identity:
        identity.password_hash = new_hashed_password
        await db.commit()

async def mark_email_verified(db: AsyncSession, user_id: uuid.UUID) -> None:
    stmt = select(AuthIdentity).where(
        AuthIdentity.user_id == user_id,
        AuthIdentity.provider == "password"
    )
    result = await db.execute(stmt)
    identity = result.scalar_one_or_none()
    
    if identity:
        identity.is_verified = True
        await db.commit()
