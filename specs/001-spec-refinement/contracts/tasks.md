# API Contract: Task List (Paginated)

**Feature**: 001-spec-refinement
**Version**: v1 (amended)
**Date**: 2026-04-11

---

## GET /api/{user_id}/tasks

List tasks for the authenticated user with pagination, sorting, and filtering.

**Security**: JWT required. The `user_id` in the path MUST match the `user_id` claim in the JWT. Returns 403 if mismatched.

### Request

**Headers**:
- `Authorization: Bearer <jwt_token>` (required)

**Query Parameters**:

| Param | Type | Default | Constraints | Description |
|-------|------|---------|-------------|-------------|
| page | integer | 1 | >= 1 | Page number |
| limit | integer | 50 | 1-100 | Items per page |
| sort | string | "created_at" | Allowlist: `created_at`, `priority`, `due_date`, `completed`, `updated_at` | Sort field |
| order | string | "desc" | `asc` or `desc` | Sort direction |
| completed | boolean | null | true/false | Filter by completion status |
| priority | string | null | `none`/`low`/`medium`/`high` | Filter by priority |
| category_id | integer | null | valid category ID | Filter by category |
| search | string | null | max 100 chars | Search in title/description |

**Example**: `GET /api/7/tasks?page=2&limit=25&sort=due_date&order=asc&priority=high`

### Response

**200 OK**:
```json
{
  "data": [
    {
      "id": 101,
      "title": "Deploy to production",
      "description": "Final deployment step",
      "completed": false,
      "priority": "high",
      "due_date": "2026-04-15T00:00:00Z",
      "is_archived": false,
      "categories": [
        { "id": 42, "name": "Work" }
      ],
      "created_at": "2026-04-10T08:00:00Z",
      "updated_at": "2026-04-11T10:00:00Z"
    }
  ],
  "pagination": {
    "page": 2,
    "limit": 25,
    "total": 73,
    "total_pages": 3
  }
}
```

**400 Bad Request** (invalid params):
```json
{
  "error": "Invalid query parameter",
  "details": [
    {
      "field": "sort",
      "message": "Sort field 'priority' must be one of: created_at, priority, due_date, completed, updated_at"
    }
  ]
}
```

**401 Unauthorized** (missing/invalid JWT):
```json
{
  "error": "Unauthorized"
}
```

**403 Forbidden** (user_id mismatch):
```json
{
  "error": "Access denied: user_id in path does not match authenticated user"
}
```

---

## POST /api/{user_id}/tasks

Create a new task.

**Security**: JWT required. Path `user_id` must match JWT `user_id` claim.

### Request

**Body**:
```json
{
  "title": "Review pull request",
  "description": "Check the auth module changes",
  "priority": "medium",
  "due_date": "2026-04-20T17:00:00Z",
  "category_ids": [42, 43]
}
```

| Field | Type | Required | Constraints |
|-------|------|----------|-------------|
| title | string | Yes | 1-255 chars, non-whitespace |
| description | string | No | Any length |
| priority | string | No | `none`/`low`/`medium`/`high`; default `none` |
| due_date | datetime | No | ISO 8601 format |
| category_ids | integer[] | No | Array of valid category IDs for this user |

### Response

**201 Created**:
```json
{
  "id": 102,
  "title": "Review pull request",
  "description": "Check the auth module changes",
  "completed": false,
  "priority": "medium",
  "due_date": "2026-04-20T17:00:00Z",
  "is_archived": false,
  "categories": [
    { "id": 42, "name": "Work" },
    { "id": 43, "name": "Personal" }
  ],
  "created_at": "2026-04-11T12:00:00Z",
  "updated_at": "2026-04-11T12:00:00Z"
}
```

**400 Bad Request** (validation failure):
```json
{
  "error": "Validation error",
  "details": [
    {
      "field": "title",
      "message": "Title must be 1-255 characters"
    }
  ]
}
```

**403 Forbidden** (task limit reached):
```json
{
  "error": "Task limit reached. Please complete or delete tasks to create new ones."
}
```

**409 Conflict** (optimistic locking — concurrent update):
```json
{
  "error": "This task was modified by another request. Please refresh and try again."
}
```

---

## PUT /api/{user_id}/tasks/{task_id}

Update a task.

### Request

Same body schema as POST. All fields optional; only provided fields are updated.

### Response

**200 OK**: Updated task object
**400 Bad Request**: Validation failure
**403 Forbidden**: Task does not belong to user
**404 Not Found**: Task does not exist
**409 Conflict**: Optimistic locking failure (updated_at stale)

---

## DELETE /api/{user_id}/tasks/{task_id}

Delete a task (soft delete: sets `is_archived = TRUE` and removes category associations).

### Response

**204 No Content**: Success
**404 Not Found**: Task does not exist
**403 Forbidden**: Task does not belong to user

---

## PATCH /api/{user_id}/tasks/{task_id}/complete

Toggle task completion status.

### Request

**Body**:
```json
{
  "completed": true
}
```

### Response

**200 OK**: Updated task object with `completed: true` and updated `updated_at`
**404 Not Found**: Task does not exist
**403 Forbidden**: Task does not belong to user
