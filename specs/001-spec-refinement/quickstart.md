# Quickstart: Todo App Specification Refinement

**Feature**: 001-spec-refinement
**Date**: 2026-04-11

## Prerequisites

- Python 3.13+ with `uv` package manager
- Node.js 20+ with npm/pnpm
- Neon Serverless PostgreSQL (DATABASE_URL in `.env`)
- Docker Compose (optional, for local dev with all services)

## Backend Setup

```bash
# Navigate to backend
cd phase2/backend

# Install dependencies
uv sync

# Set environment variables
cp .env.example .env
# Edit .env: set DATABASE_URL, BETTER_AUTH_SECRET

# Run database migrations (adds new columns + tables)
uv run python -m sqlmodel migrate

# Start development server
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Frontend Setup

```bash
# Navigate to frontend
cd phase2/frontend

# Install dependencies
npm install

# Set environment variables
cp .env.example .env
# Edit .env: set NEXT_PUBLIC_API_URL=http://localhost:8000

# Start development server
npm run dev
```

## Verify New Features

### 1. Task Priority & Categories

```bash
# Create a category
curl -X POST http://localhost:8000/api/auth/categories \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Work"}'

# Create a task with priority and category
curl -X POST http://localhost:8000/api/7/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "High priority task",
    "priority": "high",
    "due_date": "2026-04-20T17:00:00Z",
    "category_ids": [1]
  }'

# List tasks with pagination
curl "http://localhost:8000/api/7/tasks?page=1&limit=10&sort=priority&order=asc" \
  -H "Authorization: Bearer $TOKEN"
```

### 2. Rate Limiting

```bash
# Attempt 6 logins (should trigger 429 on 6th)
for i in {1..6}; do
  curl -X POST http://localhost:8000/api/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email": "test@test.com", "password": "wrong"}'
  echo "--- Attempt $i ---"
done
```

### 3. Structured Logging

Check backend stdout for JSON log entries:
```json
{"timestamp":"2026-04-11T10:30:00Z","method":"POST","path":"/api/auth/login","status_code":200,"latency_ms":45,"user_id":7,"ip_address":"192.168.1.0","correlation_id":"a1b2c3d4-..."}
```

## Docker Compose (Full Stack)

```bash
# From repo root
docker compose up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

## Run Tests

```bash
# Backend tests
cd phase2/backend
uv run pytest

# Frontend tests
cd phase2/frontend
npm run test
```

## Key Files Changed

| File | Change |
|------|--------|
| `backend/models.py` | Added Priority enum, due_date, is_archived, Category, TaskCategory |
| `backend/middleware/rate_limiter.py` | NEW: Rate limiting middleware |
| `backend/middleware/logging.py` | NEW: Structured logging middleware |
| `backend/routes/categories.py` | NEW: Category CRUD routes |
| `backend/routes/tasks.py` | Modified: pagination, sorting, limit enforcement |
| `backend/routes/auth.py` | Modified: rate limiting on login/register/forgot-password |
| `frontend/components/TaskForm.tsx` | Modified: priority, due_date, category fields + inline validation |
| `frontend/components/TaskList.tsx` | Modified: pagination controls, empty state, skeleton loader |
| `frontend/components/ui/ErrorBanner.tsx` | NEW: Auth error banner component |
| `frontend/components/ui/EmptyState.tsx` | NEW: Empty state with CTA component |
| `frontend/components/ui/SkeletonLoader.tsx` | NEW: Skeleton loading component |
| `frontend/lib/api.ts` | Modified: pagination params, rate limit retry |
