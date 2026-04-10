"""
Authentication Service - JWT Token Management with Sliding Window Refresh

This service handles:
- JWT token generation with 7-day expiration (FR-002)
- Token verification and validation
- Sliding window refresh (refresh when <24h remaining) (FR-002.2)
- Secure token structure with user_id, email, exp claims

[Tasks]: T008, T009, T010, T014
[From]: spec-refinement/spec.md §FR-002, FR-002.2
[Plan]: spec-refinement/plan.md §Phase 2
"""

from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from config import settings
from models import User
import uuid


# Token expiration settings (FR-002: 7 days)
TOKEN_EXPIRE_DAYS = 7
TOKEN_EXPIRE_SECONDS = TOKEN_EXPIRE_DAYS * 24 * 60 * 60

# Sliding window refresh threshold (FR-002.2: refresh when <24h remaining)
REFRESH_THRESHOLD_HOURS = 24
REFRESH_THRESHOLD_SECONDS = REFRESH_THRESHOLD_HOURS * 60 * 60


def create_jwt_token(user: User) -> str:
    """
    Create JWT token with 7-day expiration.
    
    Token structure (FR-002):
    - jti: User ID (JWT ID)
    - sub: User ID (Subject)
    - email: User email
    - name: User name
    - iat: Issued at timestamp
    - exp: Expiration timestamp (7 days from issuance)
    
    [Task]: T010
    """
    now = datetime.utcnow()
    expire = now + timedelta(days=TOKEN_EXPIRE_DAYS)
    
    payload = {
        "jti": str(user.id),  # JWT ID - user ID (Better Auth compatible)
        "sub": str(user.id),  # Subject - user ID
        "email": user.email,
        "name": user.name,
        "iat": now,  # Issued at
        "exp": expire  # Expires in 7 days (FR-002)
    }
    
    token = jwt.encode(
        payload,
        settings.BETTER_AUTH_SECRET,
        algorithm="HS256"
    )
    
    return token


def verify_jwt_token(token: str) -> Dict[str, Any]:
    """
    Verify JWT token and return payload.
    
    Validates:
    - Token signature
    - Token expiration
    - Token structure
    
    [Task]: T008
    """
    try:
        # Decode and verify the JWT token
        payload = jwt.decode(
            token,
            settings.BETTER_AUTH_SECRET,
            algorithms=["HS256"],
            options={
                "verify_aud": False,  # Disable audience check for Better Auth compatibility
                "verify_iss": False   # Disable issuer check
            }
        )
        
        # Verify required claims exist
        if "jti" not in payload and "sub" not in payload:
            raise InvalidTokenError("Token missing user ID (jti or sub)")
        
        if "email" not in payload:
            raise InvalidTokenError("Token missing email claim")
        
        if "exp" not in payload:
            raise InvalidTokenError("Token missing expiration (exp) claim")
        
        return payload
        
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except InvalidTokenError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")


def get_token_expiration(token: str) -> datetime:
    """
    Get token expiration time.
    
    [Task]: T008
    """
    try:
        payload = jwt.decode(
            token,
            settings.BETTER_AUTH_SECRET,
            algorithms=["HS256"],
            options={"verify_exp": False}  # Don't verify expiration, just decode
        )
        
        exp_timestamp = payload.get("exp")
        if not exp_timestamp:
            raise InvalidTokenError("Token missing expiration claim")
        
        return datetime.fromtimestamp(exp_timestamp)
        
    except InvalidTokenError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")


def should_refresh_token(token: str) -> bool:
    """
    Check if token should be refreshed using sliding window strategy.
    
    Sliding window refresh (FR-002.2):
    - Refresh when remaining lifetime < 24 hours
    - Allows seamless extension of active sessions
    - Prevents interruption for active users
    
    [Task]: T009
    """
    try:
        exp_time = get_token_expiration(token)
        now = datetime.utcnow()
        
        # Calculate remaining lifetime
        remaining_lifetime = exp_time - now
        
        # Refresh if remaining lifetime < 24 hours
        should_refresh = remaining_lifetime.total_seconds() < REFRESH_THRESHOLD_SECONDS
        
        return should_refresh
        
    except Exception:
        # If we can't determine expiration, don't refresh
        return False


def refresh_jwt_token(token: str, user: User) -> Optional[str]:
    """
    Refresh JWT token if within sliding window threshold.
    
    Sliding window strategy (FR-002.2):
    - Only refresh if remaining lifetime < 24 hours
    - Returns new token with extended expiration (7 days from now)
    - Returns None if token doesn't need refresh yet
    
    [Task]: T009
    """
    # Check if token should be refreshed
    if not should_refresh_token(token):
        return None
    
    # Generate new token with fresh 7-day expiration
    new_token = create_jwt_token(user)
    
    return new_token


def get_user_from_token(token: str) -> Optional[uuid.UUID]:
    """
    Extract user ID from JWT token.
    
    [Task]: T010
    """
    try:
        payload = verify_jwt_token(token)
        
        # Try jti first (Better Auth standard), then sub
        user_id = payload.get("jti") or payload.get("sub")
        
        if not user_id:
            return None
        
        return uuid.UUID(user_id)
        
    except Exception:
        return None


def log_token_operation(operation: str, user_id: uuid.UUID, token_info: Dict[str, Any]):
    """
    Log token operations for security audit trail.
    
    Logs:
    - Token issuance
    - Token refresh
    - Token expiration
    - Token validation failures
    
    [Task]: T014
    """
    import logging
    
    logger = logging.getLogger(__name__)
    
    log_entry = {
        "operation": operation,
        "user_id": str(user_id),
        "timestamp": datetime.utcnow().isoformat(),
        **token_info
    }
    
    if operation == "issuance":
        logger.info(f"Token issued: {log_entry}")
    elif operation == "refresh":
        logger.info(f"Token refreshed: {log_entry}")
    elif operation == "expiration":
        logger.warning(f"Token expired: {log_entry}")
    elif operation == "validation_failure":
        logger.warning(f"Token validation failed: {log_entry}")
    else:
        logger.debug(f"Token operation: {log_entry}")


# Import HTTPException for error handling
from fastapi import HTTPException
