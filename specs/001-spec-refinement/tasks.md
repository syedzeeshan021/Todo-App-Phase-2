# Tasks: Todo Full-Stack Web Application - Specification Refinement

**Input**: Design documents from `/specs/001-spec-refinement/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅, quickstart.md ✅

**Tests**: Tests included — specification defines measurable success criteria (SC-001, SC-009) and explicit error handling requirements.

**Organization**: Tasks are grouped by the capability area each refinement introduces. Foundational middleware tasks block all downstream feature tasks. Each user story (US1-US7) from the original spec maps to the refinement tasks that extend it.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies on incomplete tasks)
- **[USx]**: Which user story this task extends (US1=Auth, US2=View Tasks, US3=Create Tasks, US4=Update Tasks, US5=Complete Tasks, US6=Delete Tasks, US7=Multi-User Isolation)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `phase2/backend/`, `phase2/frontend/`
- All paths are absolute from repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify existing project structure and dependencies

- [x] T001 Verify phase2/ backend and frontend project structures exist and are functional
- [x] T002 [P] Verify no new backend dependencies needed (rate limiter is pure Python; confirm in phase2/backend/pyproject.toml)
- [x] T003 [P] Add date picker library to phase2/frontend/package.json if native HTML datetime picker insufficient (evaluate react-day-picker or keep native)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core middleware and data model changes that MUST be complete before ANY refinement feature can work

**⚠️ CRITICAL**: No user story refinement work can begin until this phase is complete

- [x] T004 Create Priority enum and add priority, due_date, is_archived columns to Task model in phase2/backend/models.py
- [x] T005 [P] Create Category model and TaskCategory junction model in phase2/backend/models.py
- [x] T006 [P] Create database migration script: ALTER TABLE tasks (add columns), CREATE TABLE categories, CREATE TABLE task_categories, CREATE indexes in phase2/backend/migrations/
- [x] T007 Create structured logging middleware in phase2/backend/middleware/logging.py
- [x] T008 Create sliding window rate limiter middleware in phase2/backend/middleware/rate_limiter.py
- [x] T009 Register logging middleware in phase2/backend/main.py (add to middleware stack)
- [x] T010 Register rate limiter middleware in phase2/backend/main.py (add to middleware stack)
- [x] T011 Add pagination response schemas (PaginationInfo, PaginatedResponse) in phase2/backend/schemas.py
- [x] T012 Add Category schemas (CategoryCreate, CategoryUpdate, CategoryRead) in phase2/backend/schemas.py
- [x] T013 Update Task schemas to include priority, due_date, is_archived, categories fields in phase2/backend/schemas.py

**Checkpoint**: Foundation ready — middleware active, database schema extended, schemas updated. User story refinement tasks can now begin.

---

## Phase 3: User Story 1 — Authentication with Rate Limiting (Priority: P1) 🎯

**Goal**: Extend login, register, forgot-password, and logout endpoints with rate limiting per spec (5 login/15min, 3 register/15min, 3 reset/15min, exponential backoff, 429 responses with Retry-After header)

**Independent Test**: Send 6 consecutive failed login requests; 6th must return 429 with `Retry-After` header and correct error JSON. Register and reset endpoints similarly enforce their limits.

### Implementation for User Story 1

- [ ] T014 [US1] Apply rate limiter to POST /api/auth/login in phase2/backend/routes/auth.py (5 attempts/15min per email)
- [ ] T015 [US1] Apply rate limiter to POST /api/auth/register in phase2/backend/routes/auth.py (3 attempts/15min per IP)
- [ ] T016 [US1] Apply rate limiter to POST /api/auth/forgot-password in phase2/backend/routes/auth.py (3 attempts/15min per email)
- [ ] T017 [US1] Ensure 429 response includes Retry-After header and JSON body with cooldown message in phase2/backend/routes/auth.py
- [ ] T018 [US1] Verify login/register responses include structured log entries with correlation_id, user_id (post-auth), masked IP in phase2/backend/routes/auth.py

**Checkpoint**: Auth endpoints are rate-limited and structured-logged. Can test independently by hitting endpoints >limit times.

---

## Phase 4: User Story 2 — View Tasks with Pagination, Sorting, Filtering (Priority: P1) 🎯

**Goal**: Extend GET /api/{user_id}/tasks with offset-based pagination (50/page default, max 100), sorting (created_at, priority, due_date, completed, updated_at), filtering (completed, priority, category_id, search), lazy archival, empty states, skeleton loaders

**Independent Test**: Create 60 tasks, fetch with `?page=1&limit=50` → returns 50 items + pagination metadata (total=60, total_pages=2). Sort by `priority&order=asc` → high priority items last. Filter `?priority=high` → only high priority tasks returned. Completed tasks >90 days old are excluded from default results.

### Backend Implementation for User Story 2

- [ ] T019 [US2] Add pagination, sorting, filtering query params to GET /api/{user_id}/tasks in phase2/backend/routes/tasks.py
- [ ] T020 [US2] Implement pagination logic: OFFSET/LIMIT calculation, total count query, response envelope in phase2/backend/services/task_service.py
- [ ] T021 [US2] Implement sorting with allowlist validation (created_at, priority, due_date, completed, updated_at) in phase2/backend/services/task_service.py
- [ ] T022 [US2] Implement filtering: completed (bool), priority (enum), category_id (FK join), search (title/description ILIKE) in phase2/backend/services/task_service.py
- [ ] T023 [US2] Implement lazy archival: filter WHERE is_archived=FALSE by default; auto-archive completed tasks older than 90 days in phase2/backend/services/task_service.py
- [ ] T024 [US2] Include categories array in task response (eager load to avoid N+1) in phase2/backend/routes/tasks.py
- [ ] T025 [US2] Add structured logging for task list queries with latency_ms, user_id, query params (excluding sensitive data) in phase2/backend/routes/tasks.py

### Frontend Implementation for User Story 2

- [ ] T026 [US2] Create EmptyState component in phase2/frontend/components/ui/EmptyState.tsx (icon, message, CTA props)
- [ ] T027 [US2] Create SkeletonLoader component in phase2/frontend/components/ui/SkeletonLoader.tsx (animated gradient CSS)
- [ ] T028 [US2] Add pagination controls to TaskList component in phase2/frontend/components/TaskList.tsx (page nav, prev/next, total display)
- [ ] T029 [US2] Implement skeleton loading state for initial task list fetch in phase2/frontend/components/TaskList.tsx
- [ ] T030 [US2] Implement empty state for zero-task and zero-filter-results scenarios in phase2/frontend/components/TaskList.tsx
- [ ] T031 [US2] Update api.ts to send pagination params (page, limit, sort, order, completed, priority, category_id, search) in phase2/frontend/lib/api.ts
- [ ] T032 [US2] Parse and expose pagination metadata from API response in phase2/frontend/lib/api.ts

**Checkpoint**: Task list is paginated, sorted, filterable, with empty states and skeleton loaders. Can test independently by creating tasks and verifying pagination UI.

---

## Phase 5: User Story 3 — Create Tasks with Priority, Due Date, Categories (Priority: P1) 🎯

**Goal**: Extend POST /api/{user_id}/tasks with priority, due_date, category_ids fields. Enforce 1,000 task limit per user. Add inline form validation and optimistic UI on frontend.

**Independent Test**: Create task with priority=high, due_date set, category_ids=[1,2] → task created with all fields populated and categories array in response. Attempt to create 1,001st task → 403 with "Task limit reached" message. Frontend form validates title length inline, shows spinner on submit.

### Backend Implementation for User Story 3

- [ ] T033 [US3] Add task limit enforcement (count active tasks, return 403 if >=1000) in POST /api/{user_id}/tasks in phase2/backend/routes/tasks.py
- [ ] T034 [US3] Accept and validate priority, due_date, category_ids in request body; create Task with new fields in phase2/backend/routes/tasks.py
- [ ] T035 [US3] Create TaskCategory associations when category_ids provided (validate ownership) in phase2/backend/routes/tasks.py

### Frontend Implementation for User Story 3

- [ ] T036 [US3] Add priority select dropdown (none/low/medium/high) to TaskForm in phase2/frontend/components/TaskForm.tsx
- [ ] T037 [US3] Add due_date datetime picker to TaskForm in phase2/frontend/components/TaskForm.tsx
- [ ] T038 [US3] Add inline validation logic: on-blur validation after first submit, server error field mapping in phase2/frontend/lib/validation.ts
- [ ] T039 [US3] Implement spinner overlay and disabled state on form submit button in phase2/frontend/components/TaskForm.tsx
- [ ] T040 [US3] Implement optimistic UI update for task creation (rollback on error with toast) in phase2/frontend/components/TaskForm.tsx

**Checkpoint**: Users can create tasks with priority, due date, and categories, with inline validation and optimistic UI. Testable independently.

---

## Phase 6: User Story 4 — Update Tasks with New Fields and Optimistic Locking (Priority: P2)

**Goal**: Extend PUT /api/{user_id}/tasks/{task_id} with priority, due_date, category_ids. Enforce optimistic locking (409 on stale updated_at). Frontend: inline validation, optimistic UI rollback.

**Independent Test**: Update task with new priority value → 200 with updated object. Simultaneous update with stale updated_at → 409 with "This task was modified..." message. Frontend rolls back optimistic update on error.

### Backend Implementation for User Story 4

- [ ] T041 [US4] Accept priority, due_date updates in PUT /api/{user_id}/tasks/{task_id} in phase2/backend/routes/tasks.py
- [ ] T042 [US4] Implement optimistic locking: compare incoming updated_at with current record, return 409 if stale in phase2/backend/routes/tasks.py
- [ ] T043 [US4] Handle category_ids updates: add new associations, remove removed ones (diff and sync) in phase2/backend/routes/tasks.py

### Frontend Implementation for User Story 4

- [ ] T044 [US4] Add inline validation errors mapped to TaskForm fields on update in phase2/frontend/components/TaskForm.tsx
- [ ] T045 [US4] Implement optimistic UI rollback for task updates with toast notification (EC-001 conflict toast) in phase2/frontend/components/TaskForm.tsx

**Checkpoint**: Task updates work with new fields, optimistic locking, and optimistic UI. Independently testable.

---

## Phase 7: User Story 5 — Mark Tasks Complete with Archival Logic (Priority: P2)

**Goal**: PATCH /api/{user_id}/tasks/{task_id}/complete sets completed status. Lazy archival checks completed_at timestamp on subsequent fetches.

**Independent Test**: Mark task complete → 200 with completed=true. After 90+ days (simulated), task excluded from default list query. Test archival filter independently.

### Backend Implementation for User Story 5

- [ ] T046 [US5] Ensure PATCH complete endpoint updates completed status and sets updated_at in phase2/backend/routes/tasks.py
- [ ] T047 [US5] Implement lazy archival check: on task list fetch, update is_archived=TRUE for completed tasks with completed_at < NOW() - 90 days in phase2/backend/services/task_service.py

**Checkpoint**: Task completion works; archival logic correctly excludes old completed tasks.

---

## Phase 8: User Story 6 — Delete Tasks with Soft Delete (Priority: P2)

**Goal**: DELETE /api/{user_id}/tasks/{task_id} performs soft delete (sets is_archived=TRUE, removes category associations).

**Independent Test**: Delete task → 204. Task no longer appears in default list. Verify category associations removed but category itself persists.

### Backend Implementation for User Story 6

- [ ] T048 [US6] Implement soft delete: set is_archived=TRUE, delete TaskCategory records for task in DELETE /api/{user_id}/tasks/{task_id} in phase2/backend/routes/tasks.py

**Checkpoint**: Soft delete works; task hidden from view, category associations cleaned up.

---

## Phase 9: User Story 7 — Multi-User Isolation with Categories (Priority: P1)

**Goal**: Ensure categories are per-user (user_id on Category model, unique constraint on user_id+name). Task-category operations verify both task and category belong to same user.

**Independent Test**: User A creates category "Work". User B cannot see or assign User A's "Work" category. User B creates their own "Work" category → no conflict (separate namespaces).

### Backend Implementation for User Story 7

- [ ] T049 [US7] Add category ownership validation: verify category.user_id == authenticated user in all category routes in phase2/backend/routes/categories.py
- [ ] T050 [US7] Enforce user_id matching on task-category associations: task.user_id == category.user_id in phase2/backend/routes/categories.py
- [ ] T051 [US7] Add unique constraint on (user_id, name) for categories table in migration script

**Checkpoint**: Category isolation verified. Users cannot access each other's categories.

---

## Phase 10: Category CRUD Endpoints (Cross-Cutting — Supports US3, US4, US7)

**Goal**: Full CRUD for categories: POST, GET (list), GET (single), PUT, DELETE. Task-category association endpoints: POST /api/auth/tasks/{task_id}/categories, DELETE /api/auth/tasks/{task_id}/categories/{category_id}.

**Independent Test**: Create category → 201. List categories → array with task_count. Update category → 200. Delete category → 204 (associations removed, tasks persist). Assign category to task → 201 with updated task object.

### Backend Implementation

- [ ] T052 [P] Create POST /api/auth/categories endpoint (create category) in phase2/backend/routes/categories.py
- [ ] T053 [P] Create GET /api/auth/categories endpoint (list with task_count) in phase2/backend/routes/categories.py
- [ ] T054 [P] Create GET /api/auth/categories/{category_id} endpoint in phase2/backend/routes/categories.py
- [ ] T055 [P] Create PUT /api/auth/categories/{category_id} endpoint (update name, check duplicate) in phase2/backend/routes/categories.py
- [ ] T056 [P] Create DELETE /api/auth/categories/{category_id} endpoint (cascade associations) in phase2/backend/routes/categories.py
- [ ] T057 Create POST /api/auth/tasks/{task_id}/categories endpoint (assign category) in phase2/backend/routes/categories.py
- [ ] T058 Create DELETE /api/auth/tasks/{task_id}/categories/{category_id} endpoint (remove association) in phase2/backend/routes/categories.py

### Frontend Implementation

- [ ] T059 Create CategoryManager component (create, list, assign categories to tasks) in phase2/frontend/components/CategoryManager.tsx
- [ ] T060 Integrate CategoryManager into TaskForm for multi-select category assignment in phase2/frontend/components/TaskForm.tsx
- [ ] T061 Add empty state for categories list in CategoryManager in phase2/frontend/components/CategoryManager.tsx

**Checkpoint**: Full category management available. Users can create, edit, delete categories and assign them to tasks.

---

## Phase 11: Frontend Auth Error Handling (Extends US1)

**Goal**: Add ErrorBanner component to signin/signup pages for auth error display. Handle rate limit 429 responses with user-friendly message.

**Independent Test**: Submit invalid credentials → error banner appears at top of form with icon and message, auto-dismisses after 10 seconds. Submit 6th failed login → banner shows "Too many attempts. Please try again in N minutes."

### Frontend Implementation

- [ ] T062 Create ErrorBanner component (dismissible, auto-dismiss after 10s, close button) in phase2/frontend/components/ui/ErrorBanner.tsx
- [ ] T063 Integrate ErrorBanner into signin/page.tsx for login errors in phase2/frontend/app/signin/page.tsx
- [ ] T064 Integrate ErrorBanner into signup/page.tsx for registration errors in phase2/frontend/app/signup/page.tsx
- [ ] T065 Handle 429 responses in api.ts: parse Retry-After header, display user-friendly countdown in phase2/frontend/lib/api.ts
- [ ] T066 Add network error handling: generic "Unable to connect. Please check your connection and try again." banner in phase2/frontend/lib/api.ts

**Checkpoint**: Auth flows display contextual error banners. Rate limit errors are user-friendly.

---

## Phase 12: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple refinement areas

- [ ] T067 [P] Backend tests: rate limiting unit tests in phase2/backend/tests/test_rate_limiter.py
- [ ] T068 [P] Backend tests: pagination and sorting tests in phase2/backend/tests/test_task_pagination.py
- [ ] T069 [P] Backend tests: category CRUD and task association tests in phase2/backend/tests/test_categories.py
- [ ] T070 [P] Backend tests: structured logging verification in phase2/backend/tests/test_structured_logging.py
- [ ] T071 [P] Frontend tests: TaskForm validation, priority, due_date, category tests in phase2/frontend/tests/TaskForm.test.tsx
- [ ] T072 [P] Frontend tests: TaskList pagination, empty state, skeleton tests in phase2/frontend/tests/TaskList.test.tsx
- [ ] T073 [P] Frontend tests: ErrorBanner auth error display tests in phase2/frontend/tests/ErrorBanner.test.tsx
- [ ] T074 Security hardening: audit JWT middleware presence in phase2/backend/routes/auth.py, phase2/backend/routes/tasks.py, phase2/backend/routes/categories.py; verify user_id ownership check on every protected endpoint; add ARIA labels to phase2/frontend/components/ui/ErrorBanner.tsx, phase2/frontend/components/ui/EmptyState.tsx, phase2/frontend/components/TaskForm.tsx for WCAG 2.1 compliance
- [ ] T075 Run quickstart.md validation: verify all curl commands produce expected responses
- [ ] T076 Performance check: verify DB queries <50ms p95 with EXPLAIN ANALYZE on paginated/sorted queries (SC-009); confirm all required indexes exist: tasks(user_id), tasks(completed), tasks(user_id, completed), tasks(priority), tasks(due_date), tasks(is_archived) in phase2/backend/tests/test_performance.py
- [ ] T077 Measure registration flow completion time (target: <2min p95) and login flow completion time (target: <30s p95) per SC-001; document results in specs/001-spec-refinement/sc001-timing-report.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — **BLOCKS all user story refinement tasks**
- **User Story Phases (3-11)**: All depend on Foundational phase completion
  - User stories can proceed in parallel (if staffed) or sequentially (P1 → P2)
- **Polish (Phase 12)**: Depends on all desired user story phases being complete

### User Story Dependency Order

```
Phase 1: Setup ──→ Phase 2: Foundational ──→ Phase 3: US1 (Auth + Rate Limiting) [P1]
                                           ──→ Phase 4: US2 (View Tasks + Pagination) [P1]
                                           ──→ Phase 5: US3 (Create Tasks + New Fields) [P1]
                                           ──→ Phase 9: US7 (Multi-User Isolation + Categories) [P1]
                                           ──→ Phase 6: US4 (Update Tasks) [P2]
                                           ──→ Phase 7: US5 (Complete Tasks + Archival) [P2]
                                           ──→ Phase 8: US6 (Delete Tasks + Soft Delete) [P2]
                                           ──→ Phase 10: Category CRUD (Cross-cutting)
                                           ──→ Phase 11: Auth Error UX (US1 extension)
                                                        ──→ Phase 12: Polish & Tests
```

### Within Each User Story

- Models before services
- Services before endpoints
- Backend before frontend integration
- Core implementation before cross-cutting polish

### Parallel Opportunities

- **Phase 1**: T002, T003 can run in parallel
- **Phase 2**: T004, T005 can run in parallel (models); T007, T008 can run in parallel (middleware); T011, T012, T013 can run in parallel (schemas)
- **Phase 4**: T026, T027 can run in parallel (UI components)
- **Phase 10**: T052-T056 can all run in parallel (independent endpoints); T057, T058 can run in parallel
- **Phase 11**: T062 can run in parallel with T065 (component vs API logic)
- **Phase 12**: All test tasks T067-T073 can run in parallel (different files, no dependencies)

### Parallel Example: Foundational Phase

```bash
# Launch all model/schema tasks together:
Task: "T004 Add Priority enum, new columns to Task model in phase2/backend/models.py"
Task: "T005 Create Category and TaskCategory models in phase2/backend/models.py"
Task: "T011 Add pagination schemas in phase2/backend/schemas.py"
Task: "T012 Add Category schemas in phase2/backend/schemas.py"
Task: "T013 Update Task schemas in phase2/backend/schemas.py"

# Launch middleware tasks together:
Task: "T007 Create structured logging middleware in phase2/backend/middleware/logging.py"
Task: "T008 Create rate limiter middleware in phase2/backend/middleware/rate_limiter.py"
```

---

## Implementation Strategy

### MVP First (Phases 1-5 Only)

1. Complete Phase 1: Setup (3 tasks)
2. Complete Phase 2: Foundational (10 tasks) — **blocks everything**
3. Complete Phase 3: US1 Auth Rate Limiting (5 tasks)
4. Complete Phase 4: US2 Task Pagination (14 tasks)
5. Complete Phase 5: US3 Task Creation with New Fields (8 tasks)
6. **STOP and VALIDATE**: Test rate limiting, pagination, task creation with priority/due_date/categories
7. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational → middleware active, schema extended
2. + US1 (rate limiting) → auth endpoints protected → Test
3. + US2 (pagination) → task list paginated, sorted, filterable → Test
4. + US3 (create with new fields) → tasks have priority, due_date, categories → Test
5. + US4 (update with new fields) → updates work, optimistic locking → Test
6. + US5/US6 (complete/delete with archival) → lifecycle complete → Test
7. + US7 (category isolation) → multi-user category security → Test
8. + Category CRUD + Auth Error UX → full feature set → Test
9. Polish + Tests → full regression suite

### Parallel Team Strategy

With multiple developers:
1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: US1 (Auth Rate Limiting) + Phase 11 (Auth Error UX)
   - Developer B: US2 (Pagination) + US3 (Create with new fields)
   - Developer C: US7 (Category isolation) + Phase 10 (Category CRUD)
   - Developer D: US4/US5/US6 (Update, Complete, Delete)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies on each other
- [USx] label maps task to specific user story for traceability
- Each user story phase should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Database migration (T006) is critical — run and verify before any endpoint work
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
