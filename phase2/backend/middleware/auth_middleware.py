from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from config import settings
from models import User
from db import get_session
from sqlmodel import Session, select
from typing import Optional
import uuid

security = HTTPBearer()

def verify_token(token: str) -> dict:
    try:
        # Decode the JWT token issued by Better Auth
        payload = jwt.decode(
            token,
            settings.BETTER_AUTH_SECRET,  # Fixed: was BETTER_AUTH_SECRET (with 2 Ts)
            algorithms=["HS256"],
            # Disable audience and issuer checks for Better Auth tokens
            options={
                "verify_aud": False,
                "verify_iss": False
            }
        )
        
        # Extract user ID from the token
        user_id: str = payload.get("jti")  # Better Auth uses 'jti' as the user ID field
        if user_id is None:
            # Fallback to 'sub' if 'jti' is not present
            user_id = payload.get("sub")
        
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token - no user ID found")
        
        return payload
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
) -> User:
    token = credentials.credentials
    payload = verify_token(token)

    # Extract user ID from the token
    user_id = payload.get("jti")  # Better Auth uses 'jti' as the user ID field
    if user_id is None:
        # Fallback to 'sub' if 'jti' is not present
        user_id = payload.get("sub")
    
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token - no user ID found")

    try:
        # Convert to UUID if it's a UUID string
        try:
            user_uuid = uuid.UUID(user_id)
            user = session.exec(select(User).where(User.id == user_uuid)).first()
        except ValueError:
            # If it's not a UUID, try to find by email or other identifier
            user = session.exec(select(User).where(User.email == user_id)).first()
        
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid user ID")