"""
Sliding Window Rate Limiter Middleware

Implements rate limiting for authentication endpoints:
- Login: 5 attempts per 15-min window (scoped by email)
- Register: 3 attempts per 15-min window (scoped by IP)
- Forgot-password: 3 attempts per 15-min window (scoped by email)

Uses in-memory sliding window counter algorithm.
Exponential backoff on limit: 15 → 30 → 60 → 120 min cooldown.

Returns HTTP 429 with Retry-After header and JSON error body.

[Task]: T008
[From]: spec-refinement/spec.md §Refined Security
[Plan]: spec-refinement/plan.md §Phase 2
[Research]: spec-refinement/research.md §Decision 2
"""

import time
import json
import threading
from typing import Dict, Tuple, Optional
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint


class SlidingWindowRateLimiter:
    """
    In-memory sliding window rate limiter with exponential backoff.

    Thread-safe via lock. Resets on backend restart.

    [Task]: T008
    """

    def __init__(self):
        # Store: {key: {"attempts": int, "window_start": float, "cooldown_multiplier": int}}
        self._store: Dict[str, dict] = {}
        self._lock = threading.Lock()

    def _get_key(self, endpoint: str, identifier: str) -> str:
        """Generate rate limit key from endpoint and identifier."""
        return f"{endpoint}:{identifier}"

    def is_allowed(
        self,
        endpoint: str,
        identifier: str,
        max_attempts: int,
        base_window_seconds: int = 900  # 15 minutes
    ) -> Tuple[bool, Optional[int]]:
        """
        Check if a request is allowed under the rate limit.

        Args:
            endpoint: API endpoint identifier (e.g., "login", "register")
            identifier: Rate limit scope identifier (email or IP)
            max_attempts: Maximum allowed attempts in window
            base_window_seconds: Sliding window size in seconds (default 15 min)

        Returns:
            Tuple of (is_allowed, retry_after_seconds)
            If is_allowed is True, retry_after_seconds is None.
            If is_allowed is False, retry_after_seconds is the cooldown time.

        [Task]: T008
        """
        key = self._get_key(endpoint, identifier)
        now = time.time()

        with self._lock:
            if key not in self._store:
                # First request - initialize tracking
                self._store[key] = {
                    "attempts": 1,
                    "window_start": now,
                    "cooldown_multiplier": 1
                }
                return True, None

            record = self._store[key]
            window_start = record["window_start"]
            attempts = record["attempts"]
            cooldown_multiplier = record["cooldown_multiplier"]

            # Calculate effective window with cooldown
            effective_window = base_window_seconds * cooldown_multiplier
            window_end = window_start + effective_window

            if now >= window_end:
                # Window expired - reset
                self._store[key] = {
                    "attempts": 1,
                    "window_start": now,
                    "cooldown_multiplier": 1
                }
                return True, None

            # Within window - check attempts
            if attempts < max_attempts:
                # Still within limit
                record["attempts"] = attempts + 1
                return True, None

            # Rate limit exceeded
            retry_after = int(window_end - now)
            if retry_after < 1:
                retry_after = 1

            # Increase cooldown for next window (exponential backoff)
            record["cooldown_multiplier"] = min(cooldown_multiplier * 2, 8)  # Cap at 8x

            return False, retry_after


# Global rate limiter instance
rate_limiter = SlidingWindowRateLimiter()


class RateLimiterMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware that applies rate limiting to specific endpoints.

    Configuration:
    - POST /api/auth/login: 5 attempts/15min per email
    - POST /api/auth/register: 3 attempts/15min per IP
    - POST /api/auth/forgot-password: 3 attempts/15min per email

    [Task]: T008
    """

    # Rate limit configuration
    ENDPOINT_CONFIGS = {
        "/api/auth/signin": {  # Matches existing route (login)
            "method": "POST",
            "max_attempts": 5,
            "scope": "email",  # rate limit by email
            "endpoint_key": "login"
        },
        "/api/auth/signup": {  # Matches existing route (register)
            "method": "POST",
            "max_attempts": 3,
            "scope": "ip",  # rate limit by IP
            "endpoint_key": "register"
        },
        "/api/auth/forgot-password": {
            "method": "POST",
            "max_attempts": 3,
            "scope": "email",
            "endpoint_key": "forgot-password"
        }
    }

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        path = request.url.path

        # Check if this endpoint has rate limiting configured
        config = None
        for endpoint_path, cfg in self.ENDPOINT_CONFIGS.items():
            if path == endpoint_path and request.method == cfg["method"]:
                config = cfg
                break

        if not config:
            # No rate limit for this endpoint
            return await call_next(request)

        # Get the identifier based on scope
        if config["scope"] == "email":
            # Extract email from request body
            try:
                body = await request.json()
                identifier = body.get("email", "unknown")
            except Exception:
                identifier = "unknown"
        else:
            # Scope by IP
            client_ip = request.client.host if request.client else "unknown"
            forwarded_for = request.headers.get("X-Forwarded-For")
            if forwarded_for:
                client_ip = forwarded_for.split(",")[0].strip()
            identifier = client_ip

        # Check rate limit
        is_allowed, retry_after = rate_limiter.is_allowed(
            endpoint=config["endpoint_key"],
            identifier=identifier,
            max_attempts=config["max_attempts"]
        )

        if not is_allowed:
            # Return 429 Too Many Requests
            cooldown_minutes = retry_after // 60
            return Response(
                content=json.dumps({
                    "error": f"Too many attempts. Please try again in {cooldown_minutes} minutes."
                }),
                status_code=429,
                media_type="application/json",
                headers={"Retry-After": str(retry_after)}
            )

        return await call_next(request)
