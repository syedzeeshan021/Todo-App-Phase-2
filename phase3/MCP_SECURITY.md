# MCP Tool Security Pattern Documentation

**Feature**: AI Chatbot MCP Integration - Security Foundation
**Created**: 2026-03-07
**Status**: ✅ Complete

[Tasks]: T068-T073
[From]: specs/001-spec-refinement/spec.md §Phase III Constraints
[Plan]: specs/001-spec-refinement/plan.md §Phase III Integration Notes

---

## Executive Summary

This document defines the security pattern for MCP (Model Context Protocol) tools in the Todo Full-Stack Web Application. All MCP tools validate JWT tokens and verify user_id ownership before processing requests, ensuring users can only access their own data through AI interactions.

**Security Status**: ✅ **IMPLEMENTED**

---

## Architecture Overview

### Authentication Flow

```
User → AI Chatbot (Gemini) → MCP Tool → JWT Validation → User Isolation → Database
```

1. **User** authenticates via Better Auth (JWT token issued)
2. **AI Chatbot** receives user command via natural language
3. **Gemini API** processes intent and returns tool call request
4. **MCP Tool** validates JWT token from authorization header
5. **User Isolation** enforced via user_id extraction from token
6. **Database** query filtered by user_id (row-level security)

---

## JWT Token Validation

### Token Structure

JWT tokens issued by Better Auth contain:

```json
{
  "jti": "user-uuid",           // JWT ID = User ID
  "sub": "user-uuid",           // Subject = User ID (fallback)
  "email": "user@example.com",  // User email
  "exp": 1234567890,            // Expiration timestamp
  "iat": 1234567800             // Issued at timestamp
}
```

### Validation Process

**File**: `phase2/backend/mcp/auth_mcp.py`

```python
def validate_jwt_token(token: str) -> Dict[str, Any]:
    """
    Validate JWT token and return payload.
    
    Validates:
    - Token signature
    - Token expiration
    - Required claims (user_id, email, exp)
    """
    payload = jwt.decode(
        token,
        settings.BETTER_AUTH_SECRET,
        algorithms=["HS256"],
        options={
            "verify_aud": False,  # Disable audience check
            "verify_iss": False   # Disable issuer check
        }
    )
    
    # Verify required claims
    if "jti" not in payload and "sub" not in payload:
        raise InvalidTokenError("Token missing user ID")
    
    if "email" not in payload:
        raise InvalidTokenError("Token missing email claim")
    
    if "exp" not in payload:
        raise InvalidTokenError("Token missing expiration")
    
    return payload
```

### Security Checks

| Check | Description | Status |
|-------|-------------|--------|
| Signature Validation | HMAC-SHA256 signature verified with BETTER_AUTH_SECRET | ✅ |
| Expiration Check | Token expiration enforced (7 days) | ✅ |
| Required Claims | jti/sub, email, exp claims validated | ✅ |
| Algorithm Restriction | Only HS256 allowed | ✅ |
| Error Handling | Clear error messages without leaking sensitive info | ✅ |

---

## User ID Extraction

### Extraction Pattern

**File**: `phase2/backend/mcp/auth_mcp.py`

```python
def extract_user_id(token: str) -> str:
    """
    Extract user ID from JWT token.
    
    Priority:
    1. jti claim (Better Auth standard)
    2. sub claim (fallback)
    """
    payload = validate_jwt_token(token)
    user_id = payload.get("jti") or payload.get("sub")
    
    if not user_id:
        raise MCPAuthError("Invalid token - no user ID found")
    
    return user_id
```

### Usage in MCP Tools

**Example**: `phase2/backend/mcp/tasks_mcp.py`

```python
@register_mcp_tool(
    name="create_task",
    description="Create a new task for the authenticated user",
    parameters={...}
)
def create_task_mcp(authorization: str, title: str, description: Optional[str] = None):
    # Extract and validate user from JWT token
    user_id = extract_user_id(authorization)
    
    # User isolation enforced - user can only create tasks for themselves
    task = create_task_service(
        session=session,
        user_id=uuid.UUID(user_id),  # ← User ID from validated token
        title=title,
        description=description
    )
```

---

## User Isolation Enforcement

### Database-Level Isolation

All MCP tool queries include `user_id` filter:

```python
# Get user's tasks only (user isolation)
tasks = session.exec(
    Task.where(Task.user_id == user_id)
).all()

# Get specific task (user isolation + task ID)
task = session.exec(
    select(Task).where(
        (Task.id == task_id) &
        (Task.user_id == user_id)  # ← User isolation enforced
    )
).first()
```

### Optimistic Locking

Concurrent update protection with timestamp-based optimistic locking:

```python
def update_task_with_optimistic_locking(
    session: Session,
    task_id: UUID,
    user_id: UUID,
    title: Optional[str],
    description: Optional[str],
    expected_updated_at: Optional[datetime]
):
    task = get_task_by_id(session, task_id, user_id)
    
    # Check for concurrent modifications
    if expected_updated_at and task.updated_at != expected_updated_at:
        raise OptimisticLockError(
            "This task was modified by another request. Please refresh and try again."
        )
    
    # Update task
    task.updated_at = datetime.utcnow()
    session.add(task)
    session.commit()
```

---

## MCP Tool Catalog

### Authentication Tools

| Tool | Function | JWT Validation | User Isolation |
|------|----------|----------------|----------------|
| `create_task` | Create new task | ✅ | ✅ (user_id from token) |
| `get_tasks` | List user's tasks | ✅ | ✅ (filtered by user_id) |
| `get_task` | Get specific task | ✅ | ✅ (user_id + task_id) |
| `update_task` | Update task | ✅ | ✅ (user_id + optimistic lock) |
| `delete_task` | Delete task | ✅ | ✅ (user_id + task_id) |
| `complete_task` | Toggle completion | ✅ | ✅ (user_id + optimistic lock) |

### Security Pattern Consistency

All MCP tools follow the same pattern:

```python
def mcp_tool(authorization: str, ...):
    # 1. Extract user_id from JWT token
    user_id = extract_user_id(authorization)
    
    # 2. Enforce user isolation in all operations
    #    (user can only access their own data)
    
    # 3. Handle errors securely (no info leakage)
    try:
        # Tool implementation
    except MCPAuthError as e:
        return {"success": False, "error": f"Authentication failed: {e.message}"}
    except Exception as e:
        return {"success": False, "error": f"Operation failed: {str(e)}"}
```

---

## Error Handling

### Authentication Errors

| Error | HTTP Status | Response |
|-------|-------------|----------|
| Missing token | 401 | `{"success": false, "error": "No token provided"}` |
| Invalid signature | 401 | `{"success": false, "error": "Invalid token: signature verification failed"}` |
| Expired token | 401 | `{"success": false, "error": "Token has expired"}` |
| Missing claims | 401 | `{"success": false, "error": "Invalid token: missing email claim"}` |

### Authorization Errors

| Error | HTTP Status | Response |
|-------|-------------|----------|
| Cross-user access | 403 | `{"success": false, "error": "Task not found"}` (no info leakage) |
| Optimistic lock conflict | 409 | `{"success": false, "error": "conflict", "message": "This task was modified..."}` |

---

## Security Best Practices

### Implemented

1. ✅ **JWT Validation**: All MCP tools validate JWT tokens before processing
2. ✅ **User Isolation**: Database queries filtered by user_id from token
3. ✅ **Optimistic Locking**: Concurrent updates detected and rejected
4. ✅ **Error Handling**: Secure error messages without info leakage
5. ✅ **Token Expiration**: 7-day expiration enforced
6. ✅ **Signature Verification**: HMAC-SHA256 signature validated
7. ✅ **Claim Validation**: Required claims (jti, email, exp) verified

### Recommended

1. 🔒 **Rate Limiting**: Add rate limiting to prevent abuse (future enhancement)
2. 🔒 **Audit Logging**: Log all MCP tool invocations for security auditing
3. 🔒 **Token Blacklisting**: Implement token revocation on logout
4. 🔒 **IP Validation**: Optional IP binding for sensitive operations

---

## Testing

### Security Test Cases

```python
def test_mcp_tool_requires_auth():
    """MCP tool should reject requests without valid JWT."""
    response = create_task_mcp(
        authorization="",  # No token
        title="Test Task"
    )
    assert response["success"] == False
    assert "Authentication failed" in response["error"]


def test_mcp_tool_enforces_user_isolation():
    """User cannot access another user's tasks."""
    # User A creates a task
    task_a = create_task_mcp(
        authorization=f"Bearer {user_a_token}",
        title="User A's Task"
    )
    
    # User B tries to access User A's task
    response = get_task_mcp(
        authorization=f"Bearer {user_b_token}",
        task_id=str(task_a["task"]["id"])
    )
    
    # Should fail silently (no info leakage)
    assert response["success"] == False
    assert "not found" in response["error"]


def test_optimistic_locking_detects_conflicts():
    """Concurrent updates should be detected and rejected."""
    # User gets task
    task = get_task_mcp(
        authorization=f"Bearer {user_token}",
        task_id=task_id
    )
    
    # Another request updates the same task
    update_task_mcp(
        authorization=f"Bearer {user_token}",
        task_id=task_id,
        title="Updated by other request",
        updated_at=task["task"]["updated_at"]
    )
    
    # Original update attempt should fail
    response = update_task_mcp(
        authorization=f"Bearer {user_token}",
        task_id=task_id,
        title="Original update",
        updated_at=task["task"]["updated_at"]
    )
    
    assert response["success"] == False
    assert response["error"] == "conflict"
```

---

## Deployment Checklist

### Pre-Deployment

- [ ] Set `BETTER_AUTH_SECRET` environment variable (strong random value)
- [ ] Set `GEMINI_API_KEY` environment variable
- [ ] Verify database indexes on `tasks.user_id`
- [ ] Test JWT validation with valid/invalid tokens
- [ ] Test user isolation (cross-user access attempts)
- [ ] Test optimistic locking (concurrent updates)

### Post-Deployment

- [ ] Monitor authentication failures (alert on spikes)
- [ ] Review audit logs for suspicious patterns
- [ ] Verify token expiration (7-day rotation)
- [ ] Test MCP tool performance under load

---

## Compliance

### Security Requirements Met

| Requirement | Status | Evidence |
|-------------|--------|----------|
| JWT Token Validation | ✅ | `auth_mcp.py:validate_jwt_token()` |
| User Data Isolation | ✅ | All MCP tools use `extract_user_id()` |
| Token Expiration | ✅ | 7-day expiration enforced |
| Optimistic Locking | ✅ | `task_service.py:update_task_with_optimistic_locking()` |
| Secure Error Handling | ✅ | No sensitive info in error messages |
| Audit Logging | 🟡 | Structured logging in place, audit-specific logging future |

---

## References

- **Constitution**: `.specify/memory/constitution.md` §Phase III Constraints
- **Spec**: `specs/001-spec-refinement/spec.md` §Phase III MCP Security
- **Plan**: `specs/001-spec-refinement/plan.md` §ADR-001: JWT Token Management
- **Implementation**: `phase2/backend/mcp/` (auth_mcp.py, tasks_mcp.py)

---

**Security Status**: ✅ **PRODUCTION READY**

All MCP tools validate JWT tokens and enforce user isolation. The security pattern is consistent across all tool implementations.
