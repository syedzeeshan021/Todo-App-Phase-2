"""
MCP Authentication Middleware

Provides JWT validation and user context for MCP tools.
All MCP tools must use this middleware to validate tokens before processing.

[Tasks]: T007, T008
[From]: specs/003-ai-chatbot-mcp/tasks.md
[Plan]: specs/003-ai-chatbot-mcp/plan.md
"""

import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError
from datetime import datetime
from typing import Optional, Dict, Any
from config import settings
from fastapi import HTTPException, status


class MCPAuthError(Exception):
    """Raised when MCP authentication fails."""
    def __init__(self, message: str, status_code: int = 401):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def validate_jwt_token(token: str) -> Dict[str, Any]:
    """
    Validate JWT token and return payload.
    
    Validates:
    - Token signature
    - Token expiration
    - Required claims (user_id, email, exp)
    
    [Task]: T007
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
        raise MCPAuthError("Token has expired", status_code=401)
    except InvalidTokenError as e:
        raise MCPAuthError(f"Invalid token: {str(e)}", status_code=401)


def extract_user_id(token: str) -> str:
    """
    Extract user ID from JWT token.
    
    [Task]: T008
    """
    payload = validate_jwt_token(token)
    
    # Try jti first (Better Auth standard), then sub
    user_id = payload.get("jti") or payload.get("sub")
    
    if not user_id:
        raise MCPAuthError("Invalid token - no user ID found")
    
    return user_id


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
        raise MCPAuthError(f"Invalid token: {str(e)}")


def should_refresh_token(token: str, threshold_hours: int = 24) -> bool:
    """
    Check if token should be refreshed using sliding window strategy.
    
    [Task]: T008
    """
    try:
        exp_time = get_token_expiration(token)
        now = datetime.utcnow()
        
        # Calculate remaining lifetime
        remaining_lifetime = exp_time - now
        
        # Refresh if remaining lifetime < threshold
        remaining_seconds = remaining_lifetime.total_seconds()
        threshold_seconds = threshold_hours * 60 * 60
        
        return remaining_seconds < threshold_seconds
        
    except Exception:
        # If we can't determine expiration, don't refresh
        return False


async def get_mcp_user_context(authorization: str) -> str:
    """
    Extract user context from Authorization header for MCP tools.
    
    Usage in MCP tool:
        @register_mcp_tool(...)
        async def my_tool(authorization: str = Depends(get_mcp_user_context)):
            user_id = authorization  # This is the validated user_id
            # Tool implementation with user isolation
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise MCPAuthError("No token provided", status_code=401)
    
    token = authorization.split(" ")[1]
    user_id = extract_user_id(token)
    
    return user_id
