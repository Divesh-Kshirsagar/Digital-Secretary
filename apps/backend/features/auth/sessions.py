import uuid
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from core.config import settings
from .models import Session


def hash_token(token: str) -> str:
    """Hash a token before storing it in the database."""
    return hashlib.sha256(token.encode()).hexdigest()


def generate_refresh_token() -> str:
    """Generate a secure random string for a refresh token."""
    return secrets.token_urlsafe(64)


async def create_session(
    db: AsyncSession,
    user_id: uuid.UUID,
    device_name: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> str:
    """Create a new session and return the raw refresh token."""
    raw_token = generate_refresh_token()
    token_hash = hash_token(raw_token)

    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    session = Session(
        user_id=user_id,
        refresh_token_hash=token_hash,
        device_name=device_name,
        ip_address=ip_address,
        user_agent=user_agent,
        expires_at=expires_at,
    )

    db.add(session)
    await db.commit()

    return raw_token


async def get_session_by_token(db: AsyncSession, refresh_token: str) -> Session | None:
    """Retrieve an active session by its raw refresh token."""
    token_hash = hash_token(refresh_token)
    stmt = select(Session).where(
        Session.refresh_token_hash == token_hash,
        Session.revoked_at.is_(None),
        Session.expires_at > datetime.now(timezone.utc),
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def revoke_session(db: AsyncSession, session_id: uuid.UUID) -> None:
    """Revoke a specific session."""
    stmt = (
        update(Session)
        .where(Session.id == session_id)
        .values(revoked_at=datetime.now(timezone.utc))
    )
    await db.execute(stmt)
    await db.commit()


async def update_session_last_used(db: AsyncSession, session_id: uuid.UUID) -> None:
    """Update the last_used_at timestamp of a session."""
    stmt = (
        update(Session)
        .where(Session.id == session_id)
        .values(last_used_at=datetime.now(timezone.utc))
    )
    await db.execute(stmt)
    await db.commit()
