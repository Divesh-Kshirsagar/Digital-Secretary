from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from . import repository, passwords, sessions, verification
from features.email import service as email_service
from .schemas import UserRegisterReq, UserLoginReq, ForgotPasswordReq, ResetPasswordReq, VerifyEmailReq
import uuid

async def register_user(db: AsyncSession, req: UserRegisterReq) -> dict:
    existing = await repository.get_user_by_email(db, req.email)
    if existing:
        # Never reveal if email exists, just return success-like or generic error
        # But for registration, it's common to raise a 400.
        raise HTTPException(status_code=400, detail="Invalid credentials")

    hashed_pw = passwords.get_password_hash(req.password)
    user = await repository.create_user_with_password(db, req.email, req.name, hashed_pw)
    
    # Assign Free Plan by default
    from features.billing.models import Customer, Subscription, SubscriptionStatus, Plan
    from sqlalchemy import select
    stmt = select(Plan).where(Plan.slug == "free")
    result = await db.execute(stmt)
    free_plan = result.scalar_one_or_none()
    if free_plan:
        customer = Customer(user_id=user.id, email=user.email)
        db.add(customer)
        await db.flush()
        
        subscription = Subscription(
            customer_id=customer.id,
            plan_id=free_plan.id,
            status=SubscriptionStatus.ACTIVE
        )
        db.add(subscription)
    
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

async def forgot_password(db: AsyncSession, req: ForgotPasswordReq) -> dict:
    user = await repository.get_user_by_email(db, req.email)
    if user:
        token = await verification.create_password_reset_token(db, user.id)
        await email_service.send_password_reset_email(user.email, token)
    # Always return success to prevent email enumeration
    return {"message": "If that email exists, a password reset link has been sent."}

async def reset_password(db: AsyncSession, req: ResetPasswordReq) -> dict:
    token_record = await verification.get_valid_password_reset_token(db, req.token)
    if not token_record:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
        
    hashed_pw = passwords.get_password_hash(req.new_password)
    await repository.update_password(db, token_record.user_id, hashed_pw)
    await verification.mark_password_reset_used(db, token_record.id)
    
    return {"message": "Password successfully reset."}

async def verify_email(db: AsyncSession, req: VerifyEmailReq) -> dict:
    token_record = await verification.get_valid_email_verification_token(db, req.token)
    if not token_record:
        raise HTTPException(status_code=400, detail="Invalid or expired verification token")
        
    await repository.mark_email_verified(db, token_record.user_id)
    await verification.mark_email_verification_used(db, token_record.id)
    
    return {"message": "Email successfully verified."}
