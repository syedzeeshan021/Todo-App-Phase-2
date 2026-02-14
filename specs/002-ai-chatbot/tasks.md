# Implementation Tasks: AI-Powered Todo Chatbot

**Input**: Design documents from `/specs/002-ai-chatbot/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The examples below include test tasks. Tests are OPTIONAL - only include them if explicitly requested in the feature specification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- **Web app**: `backend/src/`, `frontend/src/`
- **Mobile**: `api/src/`, `ios/src/` or `android/src/`
- Paths shown below assume single project - adjust based on plan.md structure

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create phase2/ai-chatbot directory structure in backend
- [ ] T002 [P] Update backend requirements.txt with Google Gemini dependencies
- [ ] T003 [P] Update frontend package.json with chat interface dependencies
- [ ] T004 Configure environment variables for Google Gemini API in both frontend and backend
- [ ] T005 Set up MCP tools directory structure in backend

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T006 Extend User model with conversation-related fields in models.py
- [ ] T007 Create Conversation model in models.py with proper relationships
- [ ] T008 Create Message model in models.py with proper relationships
- [ ] T009 Implement database migration scripts for new models
- [ ] T010 Update JWT token validation middleware to work with chat endpoints
- [ ] T011 Create MCP tools base structure and authentication wrapper
- [ ] T012 Set up Google Gemini API client configuration in backend services

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Natural Language Task Creation (Priority: P1) 🎯 MVP

**Goal**: Allow users to create tasks via natural language commands like "Add task buy groceries tomorrow"

**Independent Test**: Can send a natural language command to add a task and verify the task is created in the system, delivering the core value of voice/text-based task creation.

### Implementation for User Story 1

- [ ] T013 [US1] Create add_task MCP tool in backend/tools/add_task_tool.py
- [ ] T014 [US1] Implement Google Gemini integration for intent recognition in services/ai_service.py
- [ ] T015 [US1] Create /api/users/{user_id}/chat endpoint in routes/chat.py
- [ ] T016 [US1] Implement chat message processing logic with tool calling
- [ ] T017 [US1] Add frontend chat interface component in components/ChatInterface.tsx
- [ ] T018 [US1] Connect frontend to backend chat API
- [ ] T019 [US1] Implement basic message display functionality
- [ ] T020 [US1] Add loading states and user feedback for chat interactions

**Checkpoint**: At this point, users should be able to add tasks via natural language commands

---

## Phase 4: User Story 2 - Natural Language Task Listing (Priority: P1)

**Goal**: Allow users to ask for their tasks using natural language like "Show my pending tasks" or "What are my tasks for today?"

**Independent Test**: Can send a natural language command to list tasks and verify the correct tasks are returned, delivering the core value of voice/text-based task viewing.

### Implementation for User Story 2

- [ ] T021 [US2] Create list_tasks MCP tool in backend/tools/list_tasks_tool.py
- [ ] T022 [US2] Implement task filtering logic by status in the tool
- [ ] T023 [US2] Update frontend to handle list_tasks tool responses
- [ ] T024 [US2] Implement task display in chat interface
- [ ] T025 [US2] Add proper formatting for task lists in chat responses

**Checkpoint**: At this point, users should be able to list tasks via natural language commands

---

## Phase 5: User Story 3 - Natural Language Task Updates (Priority: P2)

**Goal**: Allow users to update their tasks using natural language like "Change task 3 to 'buy milk and bread'"

**Independent Test**: Can send a natural language command to update a task and verify the changes are reflected, delivering the value of task maintenance via chat.

### Implementation for User Story 3

- [ ] T026 [US3] Create update_task MCP tool in backend/tools/update_task_tool.py
- [ ] T027 [US3] Implement task update validation and logic in the tool
- [ ] T028 [US3] Update frontend to handle update_task tool responses
- [ ] T029 [US3] Add task update confirmation messages in chat UI

**Checkpoint**: At this point, users should be able to update tasks via natural language commands

---

## Phase 6: User Story 4 - Natural Language Task Completion (Priority: P2)

**Goal**: Allow users to mark tasks as complete using natural language like "Mark task 3 as done" or "Complete 'buy groceries'"

**Independent Test**: Can send a natural language command to mark a task as complete and verify the status updates, delivering the value of progress tracking via chat.

### Implementation for User Story 4

- [ ] T030 [US4] Create complete_task MCP tool in backend/tools/complete_task_tool.py
- [ ] T031 [US4] Implement task completion logic with validation in the tool
- [ ] T032 [US4] Update frontend to handle complete_task tool responses
- [ ] T033 [US4] Add visual indicators for completed tasks in chat UI

**Checkpoint**: At this point, users should be able to mark tasks as complete via natural language commands

---

## Phase 7: User Story 5 - Natural Language Task Deletion (Priority: P2)

**Goal**: Allow users to delete tasks using natural language like "Delete task 3" or "Remove 'buy groceries'"

**Independent Test**: Can send a natural language command to delete a task and verify it's removed, delivering the value of task management via chat.

### Implementation for User Story 5

- [ ] T034 [US5] Create delete_task MCP tool in backend/tools/delete_task_tool.py
- [ ] T035 [US5] Implement task deletion logic with validation in the tool
- [ ] T036 [US5] Update frontend to handle delete_task tool responses
- [ ] T037 [US5] Add confirmation prompts for task deletion in chat UI

**Checkpoint**: At this point, users should be able to delete tasks via natural language commands

---

## Phase 8: User Story 6 - Conversation Continuity (Priority: P1)

**Goal**: Users can continue their conversation with the AI after refreshing the page or returning later

**Independent Test**: Can start a conversation, refresh the page, and resume the conversation with context preserved.

### Implementation for User Story 6

- [ ] T038 [US6] Implement conversation persistence in database
- [ ] T039 [US6] Create conversation history retrieval logic
- [ ] T040 [US6] Update chat endpoint to accept conversation_id parameter
- [ ] T041 [US6] Implement frontend conversation history loading
- [ ] T042 [US6] Add conversation context to Google Gemini API calls

**Checkpoint**: At this point, conversations should persist across page refreshes and sessions

---

## Phase 9: User Story 7 - Multi-User Isolation in Chat (Priority: P1)

**Goal**: Users cannot access or modify another user's tasks through the chat interface

**Independent Test**: Can attempt to access another user's tasks via chat commands and verify access is denied, delivering the core value of data security.

### Implementation for User Story 7

- [ ] T043 [US7] Implement user isolation checks in all MCP tools
- [ ] T044 [US7] Add user ID validation in chat endpoint
- [ ] T045 [US7] Verify JWT token contains correct user context for MCP tools
- [ ] T046 [US7] Add proper error handling for unauthorized access attempts

**Checkpoint**: At this point, user isolation should be enforced across all chat operations

---

## Phase 10: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T047 Add error handling for ambiguous user commands with clarification requests
- [ ] T048 Implement conversation history truncation for performance
- [ ] T049 Add proper loading indicators during AI processing
- [ ] T050 Add accessibility features to chat interface (keyboard nav, ARIA)
- [ ] T051 Update documentation with chatbot usage instructions
- [ ] T052 Create demo script with 8-10 example interactions
- [ ] T053 Run end-to-end tests for all chatbot functionality
- [ ] T054 Update README with new chatbot features

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in priority order (P1 → P2 → P3)
  - Some implementation within stories can run in parallel (if touching different files)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - May build on US1 components
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - May build on US1/US2 components
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - May build on US1/US2 components
- **User Story 5 (P2)**: Can start after Foundational (Phase 2) - May build on US1/US2 components
- **User Story 6 (P1)**: Can start after Foundational (Phase 2) - May build on US1-US5 components
- **User Story 7 (P1)**: Can start after Foundational (Phase 2) - Should be implemented across all stories

### Within Each User Story

- Models before services
- Services before endpoints
- Core implementation before UI integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks can run in parallel after setup
- Different MCP tools can be implemented in parallel (T013, T021, T026, T030, T034)
- Frontend and backend components can often be developed in parallel after API contracts are established

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Natural Language Task Creation)
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Add User Story 4 → Test independently → Deploy/Demo
6. Add User Story 5 → Test independently → Deploy/Demo
7. Add User Story 6 → Test independently → Deploy/Demo
8. Add User Story 7 → Test independently → Deploy/Demo

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Task Creation)
   - Developer B: User Story 2 (Task Listing)
   - Developer C: User Story 6 (Conversation Continuity)
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing (if tests included)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence