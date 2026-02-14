"""
Better Auth Server Configuration
This module sets up the backend authentication to work with Better Auth JWT tokens
"""
from better_auth import auth
from better_auth.backend import BaseBackend
from better_auth.transport import CookieTransport
from better_auth.oauth2 import JWTBearer
from datetime import timedelta
import os

# Initialize Better Auth with configuration matching the frontend
auth_backend = BaseBackend(
    secret=os.environ.get("BETTER_AUTH_SECRET", "Yr2MP8dR9wDuzHnIF0kgPxAfBawCg9Jq"),
    token_expires=timedelta(days=7),  # Token expires in 7 days
    algorithm="HS256"
)

# Configure transport to use cookies or headers as appropriate
transport = CookieTransport(cookie_name="better-auth", max_age=timedelta(days=7))

# Initialize the auth instance
auth_instance = auth(
    backend=auth_backend,
    transport=transport,
    jwt_config={
        "algorithm": "HS256",
        "expires_delta": timedelta(days=7)
    }
)

# Export the auth instance for use in routes
def get_auth():
    return auth_instance