from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from . import repository, passwords, sessions, verification
from features.email import service as email_service
from .schemas import UserRegisterReq, UserLoginReq
import uuid

async def register_user(db: AsyncSession, req: UserRegisterReq) -> dict:
    existing = await repository.get_user_by_email(db, req.email)
    if existing:
        # Never reveal if email exists, just return success-like or generic error
        # But for registration, it's common to raise a 400.
        raise HTTPException(status_code=400, detail="Invalid credentials")

    hashed_pw = passwords.get_password_hash(req.password)
    user = await repository.create_user_with_password(db, req.email, req.name, hashed_pw)
    
    token = await verification.create_email_verification_token(db, user.id)
    await email_service.send_verification_email(user.email, token)
    
    return {"message": "Registration successful. Please check your email to verify."}

async def login_user(
    db: AsyncSession, 
    req: UserLoginReq, 
    device_name: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> tuple[str, str, uuid.UUID]:
    # Validate User
    identity = await repository.get_auth_identity(db, "password", req.email)
    if not identity or not identity.password_hash:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    if not passwords.verify_password(req.password, identity.password_hash):
        raise HTTPException(status_code=400, detail="Invalid credentials")
        
    user = await db.get(repository.User, identity.user_id)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid credentials")

    # Issue Refresh Token (Session)
    refresh_token = await sessions.create_session(
        db, user.id, device_name, ip_address, user_agent
    )
    
    return refresh_token, str(user.id), user.id
