import uuid
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from .models import EmailVerificationToken, PasswordResetToken

TOKEN_EXPIRE_HOURS = 24


def hash_token(token: str) -> str:
    """Hash a token before storing it in the database."""
    return hashlib.sha256(token.encode()).hexdigest()


def generate_secure_token() -> str:
    """Generate a secure random string."""
    return secrets.token_urlsafe(32)


async def create_email_verification_token(db: AsyncSession, user_id: uuid.UUID) -> str:
    raw_token = generate_secure_token()
    token_hash = hash_token(raw_token)

    expires_at = datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS)

    # Invalidate previous tokens for this user
    await db.execute(
        update(EmailVerificationToken)
        .where(
            EmailVerificationToken.user_id == user_id,
            EmailVerificationToken.used_at.is_(None),
        )
        .values(used_at=datetime.now(timezone.utc))
    )

    token_record = EmailVerificationToken(
        user_id=user_id, token_hash=token_hash, expires_at=expires_at
    )

    db.add(token_record)
    await db.commit()
    return raw_token


async def get_valid_email_verification_token(
    db: AsyncSession, raw_token: str
) -> EmailVerificationToken | None:
    token_hash = hash_token(raw_token)
    stmt = select(EmailVerificationToken).where(
        EmailVerificationToken.token_hash == token_hash,
        EmailVerificationToken.used_at.is_(None),
        EmailVerificationToken.expires_at > datetime.now(timezone.utc),
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def mark_email_verification_used(db: AsyncSession, token_id: uuid.UUID) -> None:
    await db.execute(
        update(EmailVerificationToken)
        .where(EmailVerificationToken.id == token_id)
        .values(used_at=datetime.now(timezone.utc))
    )
    await db.commit()


async def create_password_reset_token(db: AsyncSession, user_id: uuid.UUID) -> str:
    raw_token = generate_secure_token()
    token_hash = hash_token(raw_token)

    expires_at = datetime.now(timezone.utc) + timedelta(
        hours=2
    )  # Shorter expiry for password reset

    # Invalidate previous tokens
    await db.execute(
        update(PasswordResetToken)
        .where(
            PasswordResetToken.user_id == user_id, PasswordResetToken.used_at.is_(None)
        )
        .values(used_at=datetime.now(timezone.utc))
    )

    token_record = PasswordResetToken(
        user_id=user_id, token_hash=token_hash, expires_at=expires_at
    )

    db.add(token_record)
    await db.commit()
    return raw_token


async def get_valid_password_reset_token(
    db: AsyncSession, raw_token: str
) -> PasswordResetToken | None:
    token_hash = hash_token(raw_token)
    stmt = select(PasswordResetToken).where(
        PasswordResetToken.token_hash == token_hash,
        PasswordResetToken.used_at.is_(None),
        PasswordResetToken.expires_at > datetime.now(timezone.utc),
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def mark_password_reset_used(db: AsyncSession, token_id: uuid.UUID) -> None:
    await db.execute(
        update(PasswordResetToken)
        .where(PasswordResetToken.id == token_id)
        .values(used_at=datetime.now(timezone.utc))
    )
    await db.commit()
