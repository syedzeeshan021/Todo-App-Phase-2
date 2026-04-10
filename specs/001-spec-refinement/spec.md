# Feature Specification: Todo Full-Stack Web Application - Specification Refinement

**Feature Branch**: `001-spec-refinement`
**Created**: 2026-02-22
**Status**: Draft
**Input**: Refine specification with JWT token expiration, notification mechanism, and SC-001 timing criteria

## Clarifications

### Session 2026-04-11

- Q: What fields should the Task entity include beyond title, description, completed? → A: priority (none/low/medium/high), optional due_date, optional categories/tags.
- Q: What rate limiting strategy for authentication endpoints? → A: 5 login attempts per 15-min window, then exponential backoff.
- Q: What error/empty/loading state behavior for task CRUD and auth flows? → A: Inline form validation for CRUD, banner for auth errors, empty states with CTAs.
- Q: What observability/logging strategy for the application? → A: Structured logging of all API requests (method, path, status, latency, user_id).
- Q: What are the task list scalability limits and pagination strategy? → A: Max 1,000 tasks per user; API paginates at 50 per page.

### Refined Security: Authentication Rate Limiting

The system MUST implement rate limiting on authentication endpoints to prevent brute-force attacks:

- **Login Endpoint** (`POST /api/auth/login`): Maximum 5 attempts per 15-minute sliding window, scoped by email address
- **Registration Endpoint** (`POST /api/auth/register`): Maximum 3 attempts per 15-minute sliding window, scoped by IP address
- **Password Reset Endpoint** (`POST /api/auth/forgot-password`): Maximum 3 attempts per 15-minute sliding window, scoped by email address
- **Response on Limit**: HTTP 429 Too Many Requests with body: `{"error": "Too many attempts. Please try again in {N} minutes."}` where `{N}` is the remaining cooldown time
- **Exponential Backoff**: After each rate limit trigger, the cooldown window doubles (15 min → 30 min → 60 min → 120 min)
- **Header**: Include `Retry-After` header (in seconds) in all 429 responses
- **Implementation**: Backend MUST use in-memory store (e.g., Redis or application-level sliding window counter) for rate limit state

### Refined UX: Error, Empty, and Loading States

The frontend MUST implement consistent error, empty, and loading state handling across all user-facing flows:

- **Inline Form Validation (CRUD)**:
  - Validation errors display inline beneath the relevant field within 500ms of server response
  - Invalid fields highlighted with red border and descriptive error message
  - Field-level validation triggers on blur (after first submit attempt)
  - Server-side validation errors (e.g., duplicate task title) map to the corresponding field inline

- **Authentication Error Banner**:
  - Login/registration errors display as a dismissible banner at the top of the form
  - Banner includes error icon, message, and auto-dismiss after 10 seconds
  - Network errors display generic message: "Unable to connect. Please check your connection and try again."

- **Empty States**:
  - Task list with zero tasks: Display illustration or icon with message "No tasks yet — create your first task!" and a prominent "Create Task" button
  - Filtered list with no results: "No tasks match your filters. Try adjusting your search."
  - Categories list empty: "No categories yet. Add categories to organize your tasks."

- **Loading States**:
  - Skeleton loaders for initial task list load (max 3 seconds before fallback message)
  - Spinner overlay on form submit buttons during API calls (disabled state prevents double-submit)
  - Optimistic UI updates for task CRUD (revert on error with notification per EC-001)

### Refined Observability: Structured Logging

The backend MUST implement structured logging for operational visibility and debugging:

- **API Request Logging**: Every incoming API request MUST be logged as a structured JSON entry containing:
  - `timestamp` (ISO 8601)
  - `method` (HTTP method)
  - `path` (request path, excluding query params for privacy)
  - `status_code` (HTTP response status)
  - `latency_ms` (response time in milliseconds)
  - `user_id` (authenticated user, or `null` for unauthenticated)
  - `ip_address` (client IP, masked for privacy: last octet zeroed for IPv4)

- **Log Levels**:
  - `INFO`: Successful requests (2xx, 3xx)
  - `WARN`: Client errors (4xx, excluding 401/404 for auth endpoints to reduce noise)
  - `ERROR`: Server errors (5xx), uncaught exceptions, database connection failures

- **Error Logging**: All ERROR-level entries MUST include:
  - Stack trace (sanitized — no secrets or PII)
  - Request correlation ID (for tracing across services)
  - Relevant context (user_id, endpoint, query parameters excluding sensitive fields)

- **Log Output**: Logs written to stdout (container-compatible); deployment environment routes to centralized log aggregator
- **Retention**: Minimum 30 days of log retention in production for incident investigation

### Refined Data Model: Task Entity Fields

The Task entity MUST include the following attributes beyond the base fields (id, title, description, completed, created_at, updated_at, user_id):

- **priority**: Enum field with values `none`, `low`, `medium`, `high`; defaults to `none`
- **due_date**: Optional datetime field; NULL if not set
- **categories**: Optional many-to-many relationship; tasks can belong to multiple categories (tags)
- **category model**: Separate `categories` table with `id`, `name`, `user_id`; junction table `task_categories` with `task_id`, `category_id`
- **Indexing**: Additional index on `tasks.priority` and `tasks.due_date` for sorting/filtering queries

### Refined Scalability: Task Limits and Pagination

The system MUST enforce task volume limits and implement pagination for efficient data retrieval:

- **Task Limit**: Maximum 1,000 active tasks per user (soft cap; enforce via API returning 403 Forbidden with message: "Task limit reached. Please complete or delete tasks to create new ones." once limit is reached)
- **Archived Tasks**: Completed tasks older than 90 days are lazy-archived: `is_archived` is set to `TRUE` on the next task list fetch (checked during query, not via background job). Archived tasks are excluded from default task list queries but retained in the database.
- **Pagination**: All task list endpoints MUST support pagination:
  - Default page size: 50 tasks per page
  - Query parameters: `?page=1&limit=50` (offset-based pagination)
  - Response envelope: `{"data": [...], "pagination": {"page": 1, "limit": 50, "total": 247, "total_pages": 5}}`
  - Maximum `limit` parameter: 100 (reject larger limits with 400 Bad Request)
- **Sorting**: Default sort by `created_at DESC`; supports sort by `priority ASC`, `due_date ASC`, `completed ASC`, `updated_at DESC`

## Purpose

This specification refines the original Todo Full-Stack Web Application specification (001-todo-fullstack-web) to address critical ambiguities and underspecifications identified during cross-artifact analysis. This refinement ensures implementation readiness by clarifying JWT token management, edge case handling, and success criterion measurements.

## Changes from Original Specification

### Refined FR-002: JWT Token Management

**Original**: "System MUST authenticate users via login credentials and issue JWT tokens"

**Refined FR-002**: System MUST authenticate users via login credentials and manage JWT tokens with the following specifications:

- **Token Structure**: JWT tokens MUST contain user_id, email, and expiration timestamp (exp claim)
- **Token Expiration**: Access tokens MUST expire after 7 days (168 hours) from issuance
- **Token Verification**: Every protected API endpoint MUST verify token validity and expiration before processing requests
- **Token Storage**: Frontend MUST store tokens in httpOnly cookies (primary). If httpOnly cookies are not feasible due to cross-origin deployment, fall back to secure localStorage with XSS protection measures (no token exposure in global scope, CSP headers enforced).
- **Sliding Window Refresh**: System MUST implement automatic token refresh when remaining lifetime < 24 hours
  - **Refresh Endpoint**: POST /api/auth/refresh accepts valid token and returns new token with extended expiration
  - **Frontend Handling**: Frontend MUST check token expiration before each API call and trigger refresh if needed
- **Logout**: System MUST invalidate tokens on logout (frontend clears stored tokens, backend optionally blacklists)

### Refined Edge Case: Simultaneous Updates

**Original**: "How does the system handle simultaneous updates to the same task by the same user? (The last update should take precedence with appropriate user notification)"

**Refined Edge Case EC-001**: When multiple users or the same user attempts simultaneous updates to the same task:
- **Last-Write-Wins**: The last successfully processed update takes precedence at the database level
- **Optimistic Locking**: Backend MUST use timestamp-based optimistic locking (updated_at field)
- **Conflict Detection**: If update timestamp is older than current record, backend returns 409 Conflict with error message: "This task was modified by another request. Please refresh and try again."
- **User Notification**: Frontend MUST display inline error notification within 2 seconds of conflict detection
- **Notification Mechanism**: Toast notification (top-right corner) with message: "Task was updated elsewhere. Your changes were not saved. [Refresh] [Discard]"
- **Auto-Refresh Option**: User can click "Refresh" to fetch latest task data and re-apply changes manually

### Refined SC-001: Registration and Login Timing

**Original**: "Users can complete account registration and login within 2 minutes"

**Refined SC-001**: Users can complete account registration and login flows within specified time limits:
- **Registration Flow**: New users can complete account registration in under 2 minutes, measured from landing on signup page to seeing confirmation message
  - **Includes**: Email entry, password entry, password confirmation, form submission, server processing, success message display
  - **Excludes**: Email verification (not required for initial login), password reset flows
  - **Measurement**: 95th percentile of user completion times under normal load (<100 concurrent users)
  
- **Login Flow**: Registered users can complete login in under 30 seconds, measured from landing on signin page to redirection to task dashboard
  - **Includes**: Email entry, password entry, form submission, authentication, token storage, dashboard load
  - **Excludes**: Password reset flows, account recovery
  - **Measurement**: 95th percentile of user completion times under normal load

- **Usability Validation**: Conduct usability testing with 10+ participants to verify timing criteria are achievable

### New Success Criterion SC-009: Database Performance

- **SC-009**: Database queries for task operations MUST complete in under 50ms at p95 percentile (database-level, excluding network latency)
  - **Measurement**: 95th percentile of query execution times under normal load (<100 concurrent users)
  - **Indexes Required**:
    - Index on `tasks.user_id` for user isolation queries
    - Index on `tasks.completed` for status filtering
    - Composite index on `tasks(user_id, completed)` for filtered user queries
  - **Verification**: Database query logging and performance monitoring must confirm index usage and query times

## Original Specification Reference

All other requirements, user stories, and success criteria from the original specification (001-todo-fullstack-web/spec.md) remain unchanged and in full effect. This refinement supplements rather than replaces the original specification.

### Unchanged Requirements (Reference)

**Functional Requirements FR-001, FR-003 through FR-014**: As defined in original specification

**User Stories US1-US7**: As defined in original specification with priorities maintained

**Success Criteria SC-002 through SC-008**: As defined in original specification

**Edge Cases**: All original edge cases remain, with EC-001 (simultaneous updates) refined above

## Assumptions

1. **Email Verification**: Email verification is NOT required for initial login (registration is complete upon successful account creation)
2. **Concurrent User Load**: "Normal load" for timing measurements is defined as <100 concurrent users
3. **Network Conditions**: Timing measurements assume standard broadband internet connection (>10 Mbps)
4. **Browser Support**: Timing measurements based on modern browsers (Chrome, Firefox, Safari, Edge - latest 2 versions)
5. **Token Refresh**: Token refresh is transparent to users (automatic, no user interaction required)

## Notes

- This refinement addresses 4 HIGH severity findings from cross-artifact analysis
- JWT token expiration moved from constitution examples to formal requirement (addresses U1)
- Simultaneous update edge case now has measurable criteria (addresses A1)
- SC-001 timing measurement clarified with explicit flow boundaries (addresses U3)
- Database index requirement formalized in success criteria (addresses G1)
