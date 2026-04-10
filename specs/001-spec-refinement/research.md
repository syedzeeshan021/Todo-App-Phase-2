# Research: Todo App Specification Refinement

**Date**: 2026-04-11
**Feature**: 001-spec-refinement
**Status**: Complete

## Research Scope

All Technical Context fields in plan.md are resolved (no NEEDS CLARIFICATION items). This document captures research findings for the five new capability areas introduced by the specification refinement.

---

## Decision 1: Task Entity Extensions (priority, due_date, categories)

**Context**: The spec refinement adds priority (enum), optional due_date, and optional many-to-many categories/tags to the Task entity.

**Decision**: 
- `priority` as PostgreSQL ENUM type (`none`, `low`, `medium`, `high`) defaulting to `none`, mapped to Python `Enum` via SQLModel
- `due_date` as optional `datetime` field (nullable), stored as UTC
- `categories` as separate `Category` model with `id`, `name`, `user_id`; junction table `TaskCategory` with composite primary key `(task_id, category_id)`
- Database indexes added on `tasks.priority` and `tasks.due_date`

**Rationale**:
- ENUM provides type safety at DB level; Python `Enum` integrates cleanly with SQLModel/Pydantic
- Nullable due_date avoids dummy values; NULL means "no deadline set"
- Many-to-many (not array-of-strings) enables: category-level filtering, per-user category namespaces, future category metadata (color, icon)
- Indexes support sorting and filtering queries efficiently

**Alternatives considered**:
1. **Priority as integer (0-3)**: Rejected — less readable in DB queries; ENUM is self-documenting
2. **Categories as JSONB array on Task**: Rejected — harder to enforce user isolation per category; no foreign key integrity; inefficient for "tasks in category X" queries
3. **Single tag string field (comma-separated)**: Rejected — violates 1NF; unqueryable without full-text search

---

## Decision 2: Authentication Rate Limiting

**Context**: The spec requires 5 login attempts per 15-min window (per email), 3 registration attempts per 15-min (per IP), 3 password reset per 15-min (per email), with exponential backoff.

**Decision**:
- Implement as FastAPI middleware using a **sliding window counter** algorithm
- Storage: **In-memory dictionary** for simplicity (single-instance deployment); structure allows Redis swap later
- Response: HTTP 429 with `Retry-After` header (seconds) and JSON body `{"error": "Too many attempts. Please try again in {N} minutes."}`
- Exponential backoff: cooldown doubles after each trigger (15 → 30 → 60 → 120 min)
- Rate limit state keyed by endpoint + identifier (email or IP)

**Rationale**:
- Sliding window counter provides accurate rate tracking without the drift of fixed windows
- In-memory is sufficient for current scale (<100 concurrent users, single backend instance); avoids Redis deployment complexity at this phase
- Exponential backoff is a standard brute-force mitigation pattern; progressive penalty discourages sustained attacks
- Middleware approach keeps rate limiting logic out of route handlers (separation of concerns)

**Alternatives considered**:
1. **Redis-backed rate limiting (e.g., `slowapi` with Redis)**: Rejected for current phase — adds external dependency; can upgrade when scaling beyond single instance
2. **Fixed window counter**: Rejected — allows burst at window boundaries (2x limit possible at edge)
3. **Token bucket**: Rejected — more complex; sliding window is simpler and equally effective for auth endpoints
4. **No rate limiting, CAPTCHA after N failures**: Rejected — CAPTCHA adds UX friction and third-party dependency

---

## Decision 3: UX Error/Empty/Loading States

**Context**: The spec defines inline form validation for CRUD, auth error banners, empty states with CTAs, and loading skeleton/spinner patterns.

**Decision**:
- **Inline validation**: Client-side validation on blur (after first submit attempt); server errors mapped to form fields via field name matching
- **Auth error banner**: Shared `ErrorBanner` component using React state; auto-dismiss after 10s via `setTimeout`; dismissible via close button
- **Empty states**: Dedicated `EmptyState` component accepting icon, message, CTA text, and CTA action props; used across task list, categories, filtered results
- **Loading states**: CSS-based skeleton loaders (animated gradient background) for initial load; spinner overlay on submit buttons (disabled state prevents double-submit)
- **Optimistic UI**: Task mutations update local state immediately; rollback to previous state on API error with toast notification

**Rationale**:
- Client-side blur validation gives instant feedback without server round-trip; server errors still checked for security
- Banner pattern for auth keeps errors contextual (at the form) rather than global toast (which could be missed)
- Componentized empty/loading states ensure consistency and reduce code duplication
- Optimistic UI is standard for todo apps; provides perceived instant responsiveness

**Alternatives considered**:
1. **All validation server-side only**: Rejected — poor UX; user waits for round-trip to learn about simple format errors
2. **Toast notifications for all errors**: Rejected — auth errors need to be persistent and contextual; toasts auto-dismiss too quickly for credential errors
3. **Full page loaders instead of skeletons**: Rejected — skeletons communicate structure and feel faster

---

## Decision 4: Structured Observability Logging

**Context**: The spec requires structured JSON logging for all API requests with timestamp, method, path, status_code, latency_ms, user_id, and masked IP.

**Decision**:
- Implement as **FastAPI middleware** (`BaseHTTPMiddleware`) that wraps every request
- Log format: **JSON lines** (one JSON object per line) written to stdout
- Fields: `timestamp` (ISO 8601), `method`, `path` (query params excluded for privacy), `status_code`, `latency_ms`, `user_id` (or null), `ip_address` (last IPv4 octet zeroed), `correlation_id` (UUID4 per request, set via `X-Correlation-ID` header or generated)
- Log levels: INFO (2xx/3xx), WARN (4xx except 401/404 on auth), ERROR (5xx, uncaught exceptions)
- ERROR logs include: sanitized stack trace, correlation_id, request context
- Deployment: stdout consumed by Docker/Orchestrator log driver → centralized aggregator

**Rationale**:
- JSON format is machine-parseable for log aggregators (ELK, Datadog, etc.)
- Middleware ensures zero-code-change observability — every route automatically logged
- Correlation IDs enable request tracing across middleware layers and future microservices
- IP masking balances debugging utility with privacy compliance
- Stdout output follows 12-factor app principle; container orchestrator handles routing

**Alternatives considered**:
1. **Python `logging` module with custom formatter**: Rejected — more boilerplate; middleware approach centralizes logic
2. **Third-party library (e.g., `structlog`)**: Considered but deferred — adds dependency; current approach sufficient for Phase II-III
3. **Log to file instead of stdout**: Rejected — violates 12-factor; complicates containerized deployments

---

## Decision 5: Task List Pagination & Scalability

**Context**: The spec defines max 1,000 tasks per user, 50/page default pagination, sorting options, and 90-day auto-archival of completed tasks.

**Decision**:
- **Task limit enforcement**: Count query before INSERT; return 403 if `active_tasks >= 1000`
- **Pagination**: Offset-based (`OFFSET {page * limit} LIMIT {limit}`); response envelope includes `total`, `total_pages`, `page`, `limit`
- **Sorting**: Dynamic `ORDER BY` clause based on query param; validated against allowlist (`created_at DESC` default, `priority ASC`, `due_date ASC`, `completed ASC`, `updated_at DESC`)
- **Archival**: Completed tasks with `completed_at < NOW() - INTERVAL '90 days'` get `is_archived = TRUE`; default queries filter `WHERE is_archived = FALSE`
- **Archival trigger**: Lazy archival on task list fetch (preferred for simplicity)

**Rationale**:
- Offset-based pagination is simpler to implement than cursor-based; sufficient for 1,000-task cap (max 20 pages)
- Allowlist for sorting prevents SQL injection while supporting required sort options
- Lazy archival (check on fetch) avoids needing a scheduler; negligible performance impact at current scale
- 403 for limit enforcement is explicit; message guides user to resolve (complete/delete tasks)

**Alternatives considered**:
1. **Cursor-based pagination**: Rejected — overkill for 1,000-item cap; more complex client-side (no "go to page N")
2. **Hard database limit via trigger**: Rejected — application-level 403 provides better UX with explanatory message
3. **Background cron job for archival**: Rejected — adds operational complexity; lazy archival is eventual and sufficient
4. **No archival, just hide completed tasks**: Rejected — unbounded table growth degrades query performance over time

---

## Resolution Summary

| # | Topic | Status | Decision |
|---|-------|--------|----------|
| 1 | Task entity extensions | ✅ Resolved | ENUM priority, nullable due_date, many-to-many categories |
| 2 | Auth rate limiting | ✅ Resolved | In-memory sliding window middleware, exponential backoff |
| 3 | UX error/empty/loading | ✅ Resolved | Inline validation, error banner, skeleton loaders, optimistic UI |
| 4 | Structured logging | ✅ Resolved | FastAPI middleware, JSON stdout, correlation IDs, IP masking |
| 5 | Pagination & scalability | ✅ Resolved | Offset pagination, 1K limit, lazy archival, allowlist sorting |

**All NEEDS CLARIFICATION items resolved. Ready for Phase 1 design.**
