from fastapi import APIRouter, Depends, HTTPException, Response, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from features.users.models import User

from . import schemas, service, tokens, sessions
from .dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=schemas.MessageResponse)
async def register(req: schemas.UserRegisterReq, db: AsyncSession = Depends(get_db)):
    return await service.register_user(db, req)

@router.post("/login")
async def login(
    req: schemas.UserLoginReq, 
    response: Response, 
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    refresh_token, subject_str, user_id = await service.login_user(
        db, 
        req, 
        device_name=request.headers.get("User-Agent"),
        ip_address=request.client.host if request.client else None
    )
    
    access_token = tokens.create_access_token(subject=subject_str)
    
    # Set HttpOnly Cookies
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=True, 
        samesite="lax",
        max_age=15 * 60 # 15 minutes
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=7 * 24 * 60 * 60 # 7 days
    )
    
    return {"message": "Login successful"}

@router.post("/refresh")
async def refresh_token(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Refresh token missing")
        
    session = await sessions.get_session_by_token(db, refresh_token)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
        
    access_token = tokens.create_access_token(subject=str(session.user_id))
    
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=True, 
        samesite="lax",
        max_age=15 * 60
    )
    
    return {"message": "Token refreshed"}

@router.post("/logout")
async def logout(request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        session = await sessions.get_session_by_token(db, refresh_token)
        if session:
            await sessions.revoke_session(db, session.id)
            
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "Logged out successfully"}

@router.post("/forgot-password", response_model=schemas.MessageResponse)
async def forgot_password(req: schemas.ForgotPasswordReq, db: AsyncSession = Depends(get_db)):
    return await service.forgot_password(db, req)

@router.post("/reset-password", response_model=schemas.MessageResponse)
async def reset_password(req: schemas.ResetPasswordReq, db: AsyncSession = Depends(get_db)):
    return await service.reset_password(db, req)

@router.post("/verify-email", response_model=schemas.MessageResponse)
async def verify_email(req: schemas.VerifyEmailReq, db: AsyncSession = Depends(get_db)):
    return await service.verify_email(db, req)
