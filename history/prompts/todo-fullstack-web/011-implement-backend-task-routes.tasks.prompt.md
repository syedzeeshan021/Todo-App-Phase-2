---
id: 011
title: Implement backend task routes with pagination sorting filtering archival
stage: tasks
date: 2026-04-11
surface: agent
model: qwen-code
feature: todo-fullstack-web
branch: main
user: vtc
command: Implement backend task routes for FastAPI todo application
labels: ["fastapi","tasks","pagination","sorting","filtering","archival","category-associations","optimistic-locking"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - phase2/backend/services/task_service.py
 - phase2/backend/routes/tasks.py
 - phase2/backend/models.py
 - phase2/backend/schemas.py
tests:
 - 
---

## Prompt

Implement backend task routes for a FastAPI todo application. Extend task_service.py with: get_user_tasks() returning paginated response with new fields (priority, due_date, categories eager-loaded, is_archived filtered), sorting by priority/due_date/completed/updated_at, filtering by priority/category_id/search, lazy archival (90 days), task limit (1000/user), category association helpers. Update routes/tasks.py with: GET accepting page/limit/sort/order/completed/priority/category_id/search returning TaskPaginatedResponse, POST with TaskCreate enforcing 1000 limit and category_ids, PUT with TaskUpdate handling category_ids diff/sync, PATCH ensuring updated_at is set, DELETE as soft delete setting is_archived=TRUE and removing TaskCategory associations.

## Response snapshot

Updated two files:
- `task_service.py`: Added pagination with page-based offset, sorting by 6 columns (created_at, title, priority, due_date, completed, updated_at), filtering by priority/category_id/search (ILIKE), lazy archival of completed tasks older than 90 days, task count function for 1000/user limit enforcement, category sync helpers (full replace for create, diff for update), soft delete instead of hard delete.
- `routes/tasks.py`: Replaced inline schemas with imports from schemas.py (TaskCreate, TaskUpdate, TaskRead, TaskPaginatedResponse, PaginationInfo, CategoryBrief). GET returns TaskPaginatedResponse with data + pagination envelope. POST enforces 403 on task limit. PUT handles category_ids diff sync. PATCH uses TaskCompletion schema with updated_at for optimistic locking. DELETE calls soft_delete_task.

## Outcome

- Impact: All task CRUD routes now support the refined data model with priority, due_date, categories, archival, pagination, sorting, and filtering.
- Tests: Manual verification needed for pagination response format, archival logic, task limit enforcement, category association sync.
- Files: 2 files modified (task_service.py, routes/tasks.py), 2 referenced (models.py, schemas.py).
- Next prompts: Add unit tests for service layer functions, integration tests for routes, verify API contract matches frontend expectations.
- Reflection: The service layer now has clean separation of concerns with helper functions for archival, sorting, category sync, and limit checking. Route layer focuses on request/response mapping and auth checks.

## Evaluation notes (flywheel)

- Failure modes observed: None during implementation. The _sync_categories helper had a redundant initial query that was cleaned up. get_task_by_id had an unnecessary join that was simplified.
- Graders run and results (PASS/FAIL): Not run.
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Run pytest against service functions to verify pagination count accuracy, sort order correctness, and archival date boundary.
