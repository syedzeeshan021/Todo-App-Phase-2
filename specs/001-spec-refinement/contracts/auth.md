# API Contract: Authentication (Rate Limited)

**Feature**: 001-spec-refinement
**Version**: v1 (amended)
**Date**: 2026-04-11

---

## POST /api/auth/login

Authenticate user and issue JWT token.

**Rate Limit**: 5 attempts per 15-minute sliding window (scoped by email address). Exponential backoff on limit: 15 → 30 → 60 → 120 min.

### Request

**Body**:
```json
{
  "email": "user@example.com",
  "password": "secure_password_123"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| email | string | Yes | Valid email format |
| password | string | Yes | Min 8 characters |

### Response

**200 OK**:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "id": 7,
    "email": "user@example.com"
  },
  "expires_in": 604800
}
```
`expires_in` is seconds (7 days = 604800).

**400 Bad Request** (validation failure):
```json
{
  "error": "Invalid email or password"
}
```

**401 Unauthorized** (wrong credentials):
```json
{
  "error": "Invalid email or password"
}
```

**429 Too Many Requests** (rate limit exceeded):
```json
{
  "error": "Too many attempts. Please try again in 14 minutes."
}
```
Headers: `Retry-After: 840`

---

## POST /api/auth/register

Create new user account and issue JWT token.

**Rate Limit**: 3 attempts per 15-minute sliding window (scoped by IP address).

### Request

**Body**:
```json
{
  "email": "newuser@example.com",
  "password": "secure_password_123",
  "password_confirmation": "secure_password_123"
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| email | string | Yes | Valid email, unique |
| password | string | Yes | Min 8 chars, 1 uppercase, 1 number |
| password_confirmation | string | Yes | Must match password |

### Response

**201 Created**:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "id": 8,
    "email": "newuser@example.com"
  },
  "expires_in": 604800
}
```

**400 Bad Request** (validation failure):
```json
{
  "error": "Validation error",
  "details": [
    {
      "field": "password",
      "message": "Password must contain at least one uppercase letter and one number"
    }
  ]
}
```

**409 Conflict** (email already exists):
```json
{
  "error": "An account with this email already exists"
}
```

**429 Too Many Requests** (rate limit exceeded):
```json
{
  "error": "Too many attempts. Please try again in 12 minutes."
}
```

---

## POST /api/auth/refresh

Refresh JWT token (sliding window refresh).

**Rate Limit**: None specific (protected by JWT validity requirement).

### Request

**Headers**:
- `Authorization: Bearer <jwt_token>` (required, must be valid and not yet expired)

### Response

**200 OK**:
```json
{
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "expires_in": 604800
}
```

**401 Unauthorized** (invalid/expired token):
```json
{
  "error": "Token expired or invalid"
}
```

---

## POST /api/auth/forgot-password

Request password reset.

**Rate Limit**: 3 attempts per 15-minute sliding window (scoped by email address).

### Request

**Body**:
```json
{
  "email": "user@example.com"
}
```

### Response

**200 OK**:
```json
{
  "message": "If an account exists with this email, a password reset link has been sent."
}
```
(Always returns 200 to prevent email enumeration.)

**429 Too Many Requests**:
```json
{
  "error": "Too many attempts. Please try again in 10 minutes."
}
```

---

## POST /api/auth/logout

Logout and invalidate JWT.

### Request

**Headers**:
- `Authorization: Bearer <jwt_token>` (required)

### Response

**200 OK**:
```json
{
  "message": "Logged out successfully"
}
```

**200 OK** (even if token was already invalid — idempotent):
```json
{
  "message": "Logged out successfully"
}
```
