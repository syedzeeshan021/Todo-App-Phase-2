"""
Structured Logging Middleware

Logs every incoming API request as structured JSON with:
- timestamp (ISO 8601)
- method (HTTP method)
- path (request path, excluding query params for privacy)
- status_code (HTTP response status)
- latency_ms (response time in milliseconds)
- user_id (authenticated user, or null for unauthenticated)
- ip_address (client IP, masked for privacy: last octet zeroed for IPv4)
- correlation_id (UUID4 per request)

[Task]: T007
[From]: spec-refinement/spec.md §Refined Observability
[Plan]: spec-refinement/plan.md §Phase 2
"""

import uuid
import time
import json
import logging
from datetime import datetime, timezone
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

# Configure logger
logger = logging.getLogger("api.access")


def mask_ip(ip_address: str) -> str:
    """
    Mask the last octet of an IPv4 address for privacy compliance.

    [Task]: T007
    """
    if not ip_address:
        return "0.0.0.0"
    parts = ip_address.split(".")
    if len(parts) == 4:
        parts[3] = "0"
        return ".".join(parts)
    # IPv6 or unknown - return masked
    return "::0"


class StructuredLoggingMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware that logs every request as structured JSON.

    [Task]: T007
    [From]: spec-refinement/spec.md §Refined Observability
    """

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.time()

        # Generate or use correlation ID
        correlation_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())

        # Extract client IP (handle X-Forwarded-For behind proxy)
        client_ip = request.client.host if request.client else "unknown"
        # Check for X-Forwarded-For header
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()

        masked_ip = mask_ip(client_ip)

        # Process request
        response = await call_next(request)

        # Calculate latency
        latency_ms = (time.time() - start_time) * 1000

        # Extract user_id from request state (set by auth middleware)
        user_id = None
        if hasattr(request.state, "user_id"):
            uid = request.state.user_id
            if uid:
                user_id = str(uid)

        # Determine log level based on status code
        status_code = response.status_code
        if status_code >= 500:
            level = logging.ERROR
        elif status_code >= 400:
            # Skip 401/404 for auth endpoints to reduce noise (per spec)
            path = request.url.path
            if path.startswith("/api/auth") and status_code in (401, 404):
                level = logging.DEBUG
            else:
                level = logging.WARNING
        else:
            level = logging.INFO

        # Build structured log entry
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "method": request.method,
            "path": request.url.path,  # Query params excluded for privacy
            "status_code": status_code,
            "latency_ms": round(latency_ms, 2),
            "user_id": user_id,
            "ip_address": masked_ip,
            "correlation_id": correlation_id,
        }

        # Log the entry
        logger.log(level, json.dumps(log_entry))

        # Add correlation ID to response headers
        response.headers["X-Correlation-ID"] = correlation_id

        return response
