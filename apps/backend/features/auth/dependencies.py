from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import uuid
import jwt

from core.database import get_db
from core.config import settings
from . import tokens, repository, sessions
from features.users.models import User

# This tells FastAPI where to redirect for auth in Swagger UI
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/swagger-login")

async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    token = request.cookies.get("access_token")
    if not token:
        # Check authorization header as fallback
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
        
    if not token:
        raise credentials_exception

    try:
        # FastAPI might get the token from Authorization header or we can allow cookies
        payload = tokens.decode_token(token)
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception
        user_id = uuid.UUID(user_id_str)
    except Exception:
        raise credentials_exception
        
    stmt = select(User).options(selectinload(User.preference)).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    
    if user is None:
        raise credentials_exception
    
    # Update session last used if available in cookie (Optional refinement)
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        session_obj = await sessions.get_session_by_token(db, refresh_token)
        if session_obj:
            await sessions.update_session_last_used(db, session_obj.id)
            
    return user
