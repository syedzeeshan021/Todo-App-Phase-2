---

# Tasks: Todo Full-Stack Web Application with Bonus Features

**Input**: Design documents from `/specs/001-todo-fullstack-web/`
**Prerequisites**: plan.md, spec.md, data-model.md, contracts/task-api-contract.md

**Tests**: Tests are OPTIONAL - only include them if explicitly requested in the feature specification or if user requests TDD approach.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Bonus Features**:
- Reusable Intelligence (+200 points): Subagents and Agent Skills for reusable patterns
- Multi-language Support (+100 points): i18n infrastructure preparation for Urdu in Phase III

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `phase2/frontend/`, `phase2/backend/`
- Paths shown below assume monorepo structure with separate frontend and backend

---

## Phase 1: Setup (Project Initialization)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project structure per implementation plan in phase2/
- [ ] T002 Initialize backend directory with FastAPI project structure in phase2/backend/
- [ ] T003 Initialize frontend directory with Next.js 16+ project structure in phase2/frontend/
- [ ] T004 [P] Set up Python environment with UV package manager in phase2/backend/
- [ ] T005 [P] Install backend dependencies (FastAPI, SQLModel, Neon driver, Pydantic, PyJWT) in phase2/backend/requirements.txt
- [ ] T006 [P] Install frontend dependencies (Next.js, Tailwind CSS, TypeScript, Better Auth, next-intl) in phase2/frontend/package.json
- [ ] T007 [P] Create initial .env.example files for both frontend and backend
- [ ] T008 [P] Set up .gitignore for both frontend and backend directories
- [ ] T009 [P] Configure next-intl for internationalization in phase2/frontend/next.config.js
- [ ] T010 [P] Create locale structure with en.json and ur.json (placeholder) in phase2/frontend/locales/

**Checkpoint**: Phase 1 Complete - Project structure and dependencies ready

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T011 [P] Create database models: User in phase2/backend/models.py
- [ ] T012 [P] Create database models: Task in phase2/backend/models.py
- [ ] T013 [P] Create database connection module in phase2/backend/db.py
- [ ] T014 Create database migration script for users and tasks tables in phase2/backend/migrations/
- [ ] T015 [P] Create indexes on tasks.user_id, tasks.completed, users.email in phase2/backend/migrations/
- [ ] T016 [P] Implement JWT authentication middleware in phase2/backend/middleware/auth_middleware.py
- [ ] T017 [P] Setup Better Auth server configuration in phase2/backend/better_auth_server.py
- [ ] T018 [P] Create Better Auth integration on frontend in phase2/frontend/lib/auth.ts
- [ ] T019 [P] Setup API routing structure in phase2/backend/routes/
- [ ] T020 [P] Configure error handling and logging infrastructure in phase2/backend/config.py
- [ ] T021 [P] Create i18n service for backend error messages in phase2/backend/services/i18n_service.py
- [ ] T022 [P] Create frontend API client in phase2/frontend/lib/api.ts
- [ ] T023 [P] Create Reusable Intelligence: Authentication Subagent in .specify/agents/subagents/auth-subagent.md
- [ ] T024 [P] Create Reusable Intelligence: CRUD Subagent in .specify/agents/subagents/crud-subagent.md

**Checkpoint**: Phase 2 Complete - Foundation ready (database, auth, routing, i18n, reusable subagents)

---

## Phase 3: User Story 1 - User Registration and Authentication (Priority: P1) 🎯 MVP

**Goal**: Users can sign up, sign in, and authenticate with JWT tokens

**Independent Test**: Can be fully tested by registering a new user account and verifying the account is created, then signing in and receiving a valid JWT token

### Implementation for User Story 1

- [ ] T025 [P] [US1] Create signup route handler in phase2/backend/routes/auth.py
- [ ] T026 [P] [US1] Create signin route handler in phase2/backend/routes/auth.py
- [ ] T027 [P] [US1] Create logout route handler in phase2/backend/routes/auth.py
- [ ] T028 [US1] Implement JWT token generation and validation in phase2/backend/middleware/auth_middleware.py
- [ ] T029 [US1] Add input validation for signup (email format, password strength) in phase2/backend/routes/auth.py
- [ ] T029A [US1] Implement password strength validation (min 8 chars, uppercase, lowercase, number, special char) in phase2/backend/routes/auth.py
- [ ] T030 [US1] Add error handling for duplicate emails and invalid credentials in phase2/backend/routes/auth.py
- [ ] T031 [P] [US1] Create signup page component in phase2/frontend/app/signup/page.tsx
- [ ] T032 [P] [US1] Create signin page component in phase2/frontend/app/signin/page.tsx
- [ ] T033 [US1] Implement Better Auth integration for signup/signin in phase2/frontend/app/api/auth/[...betterAuth]/route.ts
- [ ] T034 [US1] Add i18n support to signup/signin pages using next-intl in phase2/frontend/app/signup/page.tsx
- [ ] T035 [US1] Add i18n support to signup/signin pages using next-intl in phase2/frontend/app/signin/page.tsx
- [ ] T036 [US1] Create Reusable Intelligence: API Route Skill for auth endpoints in .specify/agents/skills/api-route-skill.md
- [ ] T037 [US1] Add logging for authentication operations with user_id redaction in phase2/backend/routes/auth.py

**Checkpoint**: Phase 3 Complete - User Story 1 fully functional and testable independently (users can register and authenticate)

---

## Phase 4: User Story 2 - View Personal Task List (Priority: P1)

**Goal**: Logged-in users can view their list of tasks with title, description, completion status, and timestamps

**Independent Test**: Can be fully tested by logging in and viewing the task list, verifying only the user's own tasks are displayed

### Implementation for User Story 2

- [ ] T038 [P] [US2] Create GET /api/users/{user_id}/tasks endpoint in phase2/backend/routes/tasks.py
- [ ] T039 [US2] Implement user isolation filter (query only current user's tasks) in phase2/backend/routes/tasks.py
- [ ] T040 [US2] Add query parameters for status filter (all/pending/completed) in phase2/backend/routes/tasks.py
- [ ] T041 [US2] Add sorting support (created/title/due_date) in phase2/backend/routes/tasks.py
- [ ] T042 [US2] Add pagination with limit and offset in phase2/backend/routes/tasks.py
- [ ] T043 [US2] Implement error handling for unauthorized access (401) and user not found (404) in phase2/backend/routes/tasks.py
- [ ] T044 [P] [US2] Create TaskList reusable component in phase2/frontend/components/TaskList.tsx
- [ ] T045 [P] [US2] Create TaskCard reusable component in phase2/frontend/components/TaskCard.tsx
- [ ] T046 [US2] Create dashboard page to display task list in phase2/frontend/app/dashboard/page.tsx
- [ ] T047 [US2] Integrate API client to fetch tasks in phase2/frontend/app/dashboard/page.tsx
- [ ] T048 [US2] Add loading states and empty state messages in phase2/frontend/components/TaskList.tsx
- [ ] T049 [US2] Add i18n support to task list UI using next-intl in phase2/frontend/components/TaskList.tsx
- [ ] T050 [US2] Add i18n support to task list UI using next-intl in phase2/frontend/components/TaskCard.tsx
- [ ] T051 [US2] Create Reusable Intelligence: TaskList Component Skill in .specify/agents/skills/task-list-skill.md
- [ ] T052 [US2] Create Reusable Intelligence: TaskCard Component Skill in .specify/agents/skills/task-card-skill.md
- [ ] T053 [US2] Add logging for task list operations with user_id redaction in phase2/backend/routes/tasks.py

**Checkpoint**: Phase 4 Complete - User Story 2 fully functional (users can view their tasks with filtering and sorting)

---

## Phase 5: User Story 3 - Create New Tasks (Priority: P1)

**Goal**: Logged-in users can add new tasks with title and optional description

**Independent Test**: Can be fully tested by adding a new task and verifying it appears in the task list with correct data

### Implementation for User Story 3

- [ ] T054 [P] [US3] Create POST /api/users/{user_id}/tasks endpoint in phase2/backend/routes/tasks.py
- [ ] T055 [US3] Add input validation (title required 1-200 chars, description optional max 1000 chars) in phase2/backend/routes/tasks.py
- [ ] T056 [US3] Implement user ownership assignment on task creation in phase2/backend/routes/tasks.py
- [ ] T057 [US3] Add error handling for validation errors (400) and unauthorized (401) in phase2/backend/routes/tasks.py
- [ ] T058 [P] [US3] Create TaskForm reusable component in phase2/frontend/components/TaskForm.tsx
- [ ] T059 [US3] Create new task page in phase2/frontend/app/tasks/new/page.tsx
- [ ] T060 [US3] Integrate TaskForm with API client to create tasks in phase2/frontend/app/tasks/new/page.tsx
- [ ] T061 [US3] Add form validation and error display in phase2/frontend/components/TaskForm.tsx
- [ ] T062 [US3] Add success toast notification on task creation in phase2/frontend/components/TaskForm.tsx
- [ ] T063 [US3] Add i18n support to task form using next-intl in phase2/frontend/components/TaskForm.tsx
- [ ] T064 [US3] Add i18n support to task form using next-intl in phase2/frontend/app/tasks/new/page.tsx
- [ ] T065 [US3] Create Reusable Intelligence: TaskForm Component Skill in .specify/agents/skills/task-form-skill.md
- [ ] T066 [US3] Add logging for task creation operations with user_id redaction in phase2/backend/routes/tasks.py

**Checkpoint**: Phase 5 Complete - User Story 3 fully functional (users can create new tasks with validation)

---

## Phase 6: User Story 4 - Update Existing Tasks (Priority: P2)

**Goal**: Logged-in users can update existing task's title or description

**Independent Test**: Can be fully tested by updating an existing task and verifying the changes are reflected in the task list

### Implementation for User Story 4

- [ ] T067 [P] [US4] Create PUT /api/users/{user_id}/tasks/{task_id} endpoint in phase2/backend/routes/tasks.py
- [ ] T068 [US4] Add user ownership verification (user can only update own tasks) in phase2/backend/routes/tasks.py
- [ ] T069 [US4] Add input validation for updated fields in phase2/backend/routes/tasks.py
- [ ] T070 [US4] Add error handling for task not found (404) and unauthorized (401) in phase2/backend/routes/tasks.py
- [ ] T071 [P] [US4] Add edit functionality to TaskCard component in phase2/frontend/components/TaskCard.tsx
- [ ] T072 [US4] Create edit task page in phase2/frontend/app/tasks/edit/[id]/page.tsx
- [ ] T073 [US4] Integrate TaskForm with API client to update tasks in phase2/frontend/app/tasks/edit/[id]/page.tsx
- [ ] T074 [US4] Add success toast notification on task update in phase2/frontend/app/tasks/edit/[id]/page.tsx
- [ ] T075 [US4] Add i18n support to edit task UI using next-intl in phase2/frontend/app/tasks/edit/[id]/page.tsx
- [ ] T076 [US4] Add logging for task update operations with user_id redaction in phase2/backend/routes/tasks.py

**Checkpoint**: Phase 6 Complete - User Story 4 fully functional (users can update their tasks)

---

## Phase 7: User Story 5 - Mark Tasks Complete/Incomplete (Priority: P2)

**Goal**: Logged-in users can mark tasks as complete or incomplete to track progress

**Independent Test**: Can be fully tested by marking tasks as complete/incomplete and seeing the status update in the task list

### Implementation for User Story 5

- [ ] T077 [P] [US5] Create PATCH /api/users/{user_id}/tasks/{task_id}/complete endpoint in phase2/backend/routes/tasks.py
- [ ] T078 [US5] Add user ownership verification in phase2/backend/routes/tasks.py
- [ ] T079 [US5] Add error handling for task not found (404) and unauthorized (401) in phase2/backend/routes/tasks.py
- [ ] T080 [P] [US5] Add completion toggle to TaskCard component in phase2/frontend/components/TaskCard.tsx
- [ ] T081 [US5] Implement optimistic UI update for completion toggle in phase2/frontend/components/TaskCard.tsx
- [ ] T082 [US5] Add status filter UI (All/Pending/Completed) in phase2/frontend/app/dashboard/page.tsx
- [ ] T083 [US5] Integrate status filter with task list API in phase2/frontend/app/dashboard/page.tsx
- [ ] T084 [US5] Add i18n support to completion toggle and filters using next-intl in phase2/frontend/components/TaskCard.tsx
- [ ] T085 [US5] Add logging for task completion operations with user_id redaction in phase2/backend/routes/tasks.py

**Checkpoint**: Phase 7 Complete - User Story 5 fully functional (users can mark tasks complete/incomplete with filtering)

---

## Phase 8: User Story 6 - Delete Tasks (Priority: P2)

**Goal**: Logged-in users can delete tasks that are no longer relevant

**Independent Test**: Can be fully tested by deleting a task and verifying it no longer appears in the task list

### Implementation for User Story 6

- [ ] T086 [P] [US6] Create DELETE /api/users/{user_id}/tasks/{task_id} endpoint in phase2/backend/routes/tasks.py
- [ ] T087 [US6] Add user ownership verification in phase2/backend/routes/tasks.py
- [ ] T088 [US6] Add error handling for task not found (404) and unauthorized (401) in phase2/backend/routes/tasks.py
- [ ] T089 [P] [US6] Add delete button to TaskCard component in phase2/frontend/components/TaskCard.tsx
- [ ] T090 [US6] Implement delete confirmation dialog in phase2/frontend/components/TaskCard.tsx
- [ ] T091 [US6] Add optimistic UI update on task deletion in phase2/frontend/components/TaskCard.tsx
- [ ] T092 [US6] Add success toast notification on task deletion in phase2/frontend/components/TaskCard.tsx
- [ ] T093 [US6] Add i18n support to delete functionality using next-intl in phase2/frontend/components/TaskCard.tsx
- [ ] T094 [US6] Add logging for task deletion operations with user_id redaction in phase2/backend/routes/tasks.py

**Checkpoint**: Phase 8 Complete - User Story 6 fully functional (users can delete their tasks with confirmation)

---

## Phase 9: User Story 7 - Multi-User Isolation (Priority: P1)

**Goal**: Ensure users can only access and modify their own tasks (security requirement)

**Independent Test**: Can be fully tested by attempting to access another user's tasks with a valid JWT and verifying access is denied

### Implementation for User Story 7

- [ ] T095 [P] [US7] Add JWT validation middleware to all task endpoints in phase2/backend/middleware/auth_middleware.py
- [ ] T096 [US7] Implement user_id extraction from JWT token in phase2/backend/middleware/auth_middleware.py
- [ ] T097 [US7] Add user isolation enforcement to GET endpoint (filter by authenticated user) in phase2/backend/routes/tasks.py
- [ ] T098 [US7] Add user isolation enforcement to POST endpoint (assign task to authenticated user) in phase2/backend/routes/tasks.py
- [ ] T099 [US7] Add user isolation enforcement to PUT endpoint (verify ownership) in phase2/backend/routes/tasks.py
- [ ] T100 [US7] Add user isolation enforcement to PATCH endpoint (verify ownership) in phase2/backend/routes/tasks.py
- [ ] T101 [US7] Add user isolation enforcement to DELETE endpoint (verify ownership) in phase2/backend/routes/tasks.py
- [ ] T102 [US7] Add 401 Unauthorized response for missing/invalid tokens in phase2/backend/middleware/auth_middleware.py
- [ ] T103 [US7] Add 403 Forbidden response for unauthorized access attempts in phase2/backend/routes/tasks.py
- [ ] T104 [US7] Test multi-user isolation with multiple user accounts in phase2/backend/tests/test_auth.py
- [ ] T105 [US7] Add logging for security events (unauthorized access attempts) with user_id redaction in phase2/backend/middleware/auth_middleware.py

**Checkpoint**: Phase 9 Complete - User Story 7 fully functional (multi-user isolation enforced across all endpoints)

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and bonus feature validation

- [ ] T106 [P] Create comprehensive README.md with setup instructions in phase2/README.md
- [ ] T107 [P] Create QWEN.md with Qwen Code instructions in phase2/QWEN.md
- [ ] T108 [P] Update .env.example with all required environment variables
- [ ] T109 [P] Create quickstart.md with validation test scenarios in specs/001-todo-fullstack-web/quickstart.md
- [ ] T110 [P] Run performance tests (verify <200ms API responses) in phase2/backend/tests/test_performance.py
- [ ] T111 [P] Run WCAG 2.1 AA accessibility audit in phase2/frontend/__tests__/accessibility.test.ts
- [ ] T112 [P] Validate i18n infrastructure (test language switching English/Urdu placeholder)
- [ ] T113 [P] Validate Reusable Intelligence subagents work across features
- [ ] T114 [P] Document bonus features for judges in BONUS_FEATURES.md
- [ ] T115 [P] Code cleanup and refactoring across all stories
- [ ] T116 [P] Security hardening (JWT validation, user isolation, PII redaction in logs)
- [ ] T117 [P] Create deployment scripts (deploy.sh, deploy.ps1)
- [ ] T118 [P] Prepare demo video script (<90 seconds) showing all features and bonus points

**Checkpoint**: Phase 10 Complete - Project ready for submission with all bonus features documented

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - **BLOCKS all user stories**
- **User Stories (Phase 3-9)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 10)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Independent
- **User Story 3 (P1)**: Can start after Foundational (Phase 2) - Independent
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - Independent
- **User Story 5 (P2)**: Can start after Foundational (Phase 2) - Independent
- **User Story 6 (P2)**: Can start after Foundational (Phase 2) - Independent
- **User Story 7 (P1)**: Can start after Foundational (Phase 2) - **Security cross-cutting concern**

### Within Each User Story

- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

**Phase 1 (Setup)**:
- T004, T005, T006, T007, T008, T009, T010 can all run in parallel

**Phase 2 (Foundational)**:
- T011, T012, T013, T016, T017, T018, T019, T020, T021, T022, T023, T024 can all run in parallel

**Phase 3 (US1 - Auth)**:
- T025, T026, T027, T031, T032 can all run in parallel
- T036 (Reusable Skill) can run in parallel with implementation

**Phase 4 (US2 - View Tasks)**:
- T038, T044, T045 can all run in parallel
- T051, T052 (Reusable Skills) can run in parallel with implementation

**Phase 5 (US3 - Create Tasks)**:
- T054, T058 can run in parallel
- T065 (Reusable Skill) can run in parallel with implementation

**Phase 6-9**: Similar parallel opportunities within each story

**Cross-Story Parallel**:
- Once Phase 2 completes, Phases 3-9 can run in parallel (different developers on different stories)

---

## Parallel Example: User Story 1 (Authentication)

```bash
# Launch all auth endpoint implementations together:
Task: "Create signup route handler in phase2/backend/routes/auth.py"
Task: "Create signin route handler in phase2/backend/routes/auth.py"
Task: "Create logout route handler in phase2/backend/routes/auth.py"

# Launch all auth UI components together:
Task: "Create signup page component in phase2/frontend/app/signup/page.tsx"
Task: "Create signin page component in phase2/frontend/app/signin/page.tsx"

# Launch Reusable Intelligence creation in parallel:
Task: "Create Reusable Intelligence: API Route Skill for auth endpoints in .specify/agents/skills/api-route-skill.md"
```

---

## Implementation Strategy

### MVP First (User Story 1-3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Authentication)
4. Complete Phase 4: User Story 2 (View Tasks)
5. Complete Phase 5: User Story 3 (Create Tasks)
6. **STOP and VALIDATE**: Test MVP (auth + view + create tasks)
7. Deploy/demo MVP if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (Auth) → Test independently → Deploy/Demo
3. Add User Story 2 (View Tasks) → Test independently → Deploy/Demo
4. Add User Story 3 (Create Tasks) → Test independently → Deploy/Demo (MVP!)
5. Add User Story 4 (Update Tasks) → Test independently → Deploy/Demo
6. Add User Story 5 (Complete/Incomplete) → Test independently → Deploy/Demo
7. Add User Story 6 (Delete Tasks) → Test independently → Deploy/Demo
8. Add User Story 7 (Multi-User Isolation) → Test security → Deploy/Demo
9. Complete Phase 10: Polish & Bonus Feature Validation

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Authentication)
   - Developer B: User Story 2 (View Tasks) + User Story 3 (Create Tasks)
   - Developer C: User Story 4 (Update) + User Story 5 (Complete)
   - Developer D: User Story 6 (Delete) + User Story 7 (Security)
3. Stories complete and integrate independently
4. Team reconvenes for Phase 10: Polish & Bonus Feature Validation

### Bonus Features Implementation

**Reusable Intelligence (+200 points)**:
- T023, T024: Create subagents in Phase 2
- T036: API Route Skill in Phase 3
- T051, T052: Component Skills in Phase 4
- T065: TaskForm Skill in Phase 5
- T113: Validate subagents work across features in Phase 10

**Multi-language Support (+100 points)**:
- T009, T010: i18n setup in Phase 1
- T021: Backend i18n service in Phase 2
- T034, T035: i18n in auth pages in Phase 3
- T049, T050: i18n in task components in Phase 4+
- T111: Validate language switching in Phase 10

---

## Summary

- **Total Tasks**: 118
- **Phase 1 (Setup)**: 10 tasks
- **Phase 2 (Foundational)**: 14 tasks
- **Phase 3 (US1 - Auth)**: 13 tasks
- **Phase 4 (US2 - View Tasks)**: 16 tasks
- **Phase 5 (US3 - Create Tasks)**: 13 tasks
- **Phase 6 (US4 - Update Tasks)**: 10 tasks
- **Phase 7 (US5 - Complete/Incomplete)**: 9 tasks
- **Phase 8 (US6 - Delete Tasks)**: 9 tasks
- **Phase 9 (US7 - Multi-User Isolation)**: 11 tasks
- **Phase 10 (Polish)**: 13 tasks

**Bonus Points Available**: +300 (+200 Reusable Intelligence + +100 Multi-language Support preparation)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- **Security First**: User Story 7 (Multi-User Isolation) is P1 priority and must be validated before deployment
