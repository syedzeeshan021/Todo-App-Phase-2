---

# Tasks: AI Chatbot & MCP Integration with Bonus Features

**Input**: Design documents from `/specs/002-ai-chatbot/` and `/specs/003-ai-chatbot-mcp/`
**Prerequisites**: plan.md, spec.md, data-model.md

**Tests**: Tests are OPTIONAL - only include them if explicitly requested in the feature specification or if user requests TDD approach.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Bonus Features**:
- Multi-language Support (+100 points): Urdu language support in chatbot
- Reusable Intelligence (+200 points): Leveraged from Phase II + new chat-specific subagents/skills
- Cloud-Native Blueprints (+200 points): Preparation for Phase IV Kubernetes deployment

## Format: `[ID] [P?] [Story?] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `phase2/frontend/`, `phase2/backend/`
- Paths shown below assume monorepo structure with separate frontend and backend

---

## Phase 1: Setup (Phase III Extensions)

**Purpose**: Extend Phase II structure with chat-specific infrastructure

- [ ] T001 [P] Install Google Gemini SDK in phase2/backend/requirements.txt
- [ ] T002 [P] Install React Markdown for message rendering in phase2/frontend/package.json
- [ ] T003 [P] Install additional dependencies for chat UI in phase2/frontend/package.json
- [ ] T004 [P] Add Gemini API key to .env.example in phase2/backend/.env.example
- [ ] T005 [P] Create phase4/docker/ directory for Cloud-Native Blueprints preparation
- [ ] T006 [P] Create phase4/kubernetes/ directory for Cloud-Native Blueprints preparation
- [ ] T007 [P] Extend .specify/agents/ directory for Phase III subagents and skills

**Checkpoint**: Phase 1 Complete - Dependencies and directory structure ready

---

## Phase 2: Foundational (Phase III Core Infrastructure)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T008 [P] Create Conversation model in phase2/backend/models.py
- [ ] T009 [P] Create Message model in phase2/backend/models.py
- [ ] T010 [P] Add conversation and message relationships to models in phase2/backend/models.py
- [ ] T011 [P] Create database migration for conversations and messages tables in phase2/backend/migrations/002_create_conversations_messages.py
- [ ] T012 [P] Add indexes on conversations.user_id in phase2/backend/migrations/
- [ ] T013 [P] Add indexes on messages.conversation_id in phase2/backend/migrations/
- [ ] T014 [P] Create MCP tools registry in phase2/backend/mcp/__init__.py
- [ ] T015 [P] Create MCP authentication middleware in phase2/backend/mcp/auth_mcp.py
- [ ] T016 [P] Implement JWT validation for MCP tools in phase2/backend/mcp/auth_mcp.py
- [ ] T017 [P] Implement user_id extraction from JWT for MCP tools in phase2/backend/mcp/auth_mcp.py
- [ ] T018 [P] Create AI service base structure in phase2/backend/services/ai_service.py
- [ ] T019 [P] Create chat service base structure in phase2/backend/services/chat_service.py
- [ ] T020 [P] Add health check endpoints (/health, /ready) in phase2/backend/main.py
- [ ] T021 [P] Ensure all configuration is environment-based in phase2/backend/config.py
- [ ] T022 [P] Create Reusable Intelligence: MCP Tool Subagent in .specify/agents/subagents/mcp-tool-subagent.md
- [ ] T023 [P] Create Reusable Intelligence: AI Service Subagent in .specify/agents/subagents/ai-service-subagent.md
- [ ] T024 [P] Create Reusable Intelligence: Chat Service Subagent in .specify/agents/subagents/chat-service-subagent.md

**Checkpoint**: Phase 2 Complete - Foundation ready (models, MCP infrastructure, AI services, health endpoints)

---

## Phase 3: User Story 1 - AI-Powered Task Management via Chat (Priority: P1) 🎯 MVP

**Goal**: Users can interact with AI chatbot to create, view, update, and delete tasks using natural language

**Independent Test**: Can be fully tested by having a conversation with the chatbot to create a task using natural language and verifying the task is created correctly

### Implementation for User Story 1

- [ ] T025 [P] [US1] Create add_task MCP tool in phase2/backend/mcp/tasks_mcp.py
- [ ] T026 [P] [US1] Create get_tasks MCP tool in phase2/backend/mcp/tasks_mcp.py
- [ ] T027 [P] [US1] Create get_task MCP tool in phase2/backend/mcp/tasks_mcp.py
- [ ] T028 [P] [US1] Create update_task MCP tool in phase2/backend/mcp/tasks_mcp.py
- [ ] T029 [P] [US1] Create delete_task MCP tool in phase2/backend/mcp/tasks_mcp.py
- [ ] T030 [P] [US1] Create complete_task MCP tool in phase2/backend/mcp/tasks_mcp.py
- [ ] T031 [US1] Add user isolation to all MCP tools (verify user owns task) in phase2/backend/mcp/tasks_mcp.py
- [ ] T032 [US1] Add input validation to all MCP tools in phase2/backend/mcp/tasks_mcp.py
- [ ] T033 [US1] Add error handling to all MCP tools in phase2/backend/mcp/tasks_mcp.py
- [ ] T034 [US1] Add logging for MCP tool operations with user_id redaction in phase2/backend/mcp/tasks_mcp.py
- [ ] T035 [P] [US1] Create chat page in phase2/frontend/app/chat/page.tsx
- [ ] T036 [P] [US1] Create ChatWindow component in phase2/frontend/components/Chat/ChatWindow.tsx
- [ ] T037 [P] [US1] Create MessageList component in phase2/frontend/components/Chat/MessageList.tsx
- [ ] T038 [P] [US1] Create MessageInput component in phase2/frontend/components/Chat/MessageInput.tsx
- [ ] T039 [US1] Integrate chat UI with backend API in phase2/frontend/components/Chat/ChatWindow.tsx
- [ ] T040 [US1] Add markdown rendering for AI responses in phase2/frontend/components/Chat/MessageList.tsx
- [ ] T041 [US1] Add loading states and typing indicators in phase2/frontend/components/Chat/MessageInput.tsx
- [ ] T042 [US1] Add error handling and toast notifications in phase2/frontend/components/Chat/ChatWindow.tsx
- [ ] T043 [US1] Create Reusable Intelligence: ChatInterface Skill in .specify/agents/skills/chat-interface-skill.md
- [ ] T044 [US1] Create Reusable Intelligence: MessageList Skill in .specify/agents/skills/message-list-skill.md
- [ ] T045 [US1] Create Reusable Intelligence: MessageInput Skill in .specify/agents/skills/message-input-skill.md

**Checkpoint**: Phase 3 Complete - User Story 1 fully functional (users can chat with AI to manage tasks)

---

## Phase 4: User Story 2 - Secure MCP Tool Integration (Priority: P1)

**Goal**: All MCP tools validate JWT tokens and enforce user isolation

**Independent Test**: Can be fully tested by attempting to access another user's tasks through the chatbot and verifying access is denied

### Implementation for User Story 2

- [ ] T046 [P] [US2] Add JWT validation decorator to all MCP tools in phase2/backend/mcp/auth_mcp.py
- [ ] T047 [US2] Implement token expiry checking in phase2/backend/mcp/auth_mcp.py
- [ ] T048 [US2] Add 401 Unauthorized response for missing tokens in phase2/backend/mcp/auth_mcp.py
- [ ] T049 [US2] Add 401 Unauthorized response for invalid tokens in phase2/backend/mcp/auth_mcp.py
- [ ] T050 [US2] Add 403 Forbidden response for unauthorized access attempts in phase2/backend/mcp/tasks_mcp.py
- [ ] T051 [US2] Test multi-user isolation with multiple user accounts in phase2/backend/tests/test_mcp.py
- [ ] T052 [US2] Add security event logging (unauthorized access attempts) in phase2/backend/mcp/auth_mcp.py
- [ ] T053 [US2] Add rate limiting to chat endpoint (100 requests/minute) in phase2/backend/routes/chat.py
- [ ] T054 [US2] Add PII redaction to conversation logs in phase2/backend/services/chat_service.py

**Checkpoint**: Phase 4 Complete - User Story 2 fully functional (MCP tools are secure with JWT validation and user isolation)

---

## Phase 5: User Story 3 - Conversation State Persistence (Priority: P1)

**Goal**: Chatbot conversations are saved and can be resumed across sessions

**Independent Test**: Can be fully tested by having a conversation, closing the browser, returning later, and verifying the conversation history is loaded

### Implementation for User Story 3

- [ ] T055 [P] [US3] Create POST /api/conversations endpoint in phase2/backend/routes/chat.py
- [ ] T056 [P] [US3] Create GET /api/conversations endpoint (list user's conversations) in phase2/backend/routes/chat.py
- [ ] T057 [P] [US3] Create GET /api/conversations/{id} endpoint (get specific conversation) in phase2/backend/routes/chat.py
- [ ] T058 [P] [US3] Create GET /api/conversations/{id}/messages endpoint in phase2/backend/routes/chat.py
- [ ] T059 [P] [US3] Create POST /api/conversations/{id}/messages endpoint in phase2/backend/routes/chat.py
- [ ] T060 [US3] Implement conversation auto-title generation from first message in phase2/backend/services/chat_service.py
- [ ] T061 [US3] Add user isolation to all conversation endpoints in phase2/backend/routes/chat.py
- [ ] T062 [US3] Add error handling for conversation not found (404) in phase2/backend/routes/chat.py
- [ ] T063 [P] [US3] Create ConversationHistory component in phase2/frontend/components/Chat/ConversationHistory.tsx
- [ ] T064 [US3] Load conversation history on chat page load in phase2/frontend/app/chat/page.tsx
- [ ] T065 [US3] Implement conversation switching in phase2/frontend/components/Chat/ConversationHistory.tsx
- [ ] T066 [US3] Add new conversation button in phase2/frontend/components/Chat/ConversationHistory.tsx
- [ ] T067 [US3] Add conversation timestamps and preview text in phase2/frontend/components/Chat/ConversationHistory.tsx
- [ ] T068 [US3] Add i18n support to conversation history using next-intl in phase2/frontend/components/Chat/ConversationHistory.tsx
- [ ] T069 [US3] Create Reusable Intelligence: Conversation Service Subagent in .specify/agents/subagents/conversation-service-subagent.md

**Checkpoint**: Phase 5 Complete - User Story 3 fully functional (conversations persist and can be resumed)

---

## Phase 6: User Story 4 - Intent Recognition & Tool Routing (Priority: P2)

**Goal**: AI understands user intent and routes requests to appropriate MCP tools

**Independent Test**: Can be fully tested by using various phrasings for the same intent and verifying all are recognized correctly

### Implementation for User Story 4

- [ ] T070 [P] [US4] Configure Google Gemini API in phase2/backend/services/ai_service.py
- [ ] T071 [US4] Implement intent recognition using Gemini AI in phase2/backend/services/ai_service.py
- [ ] T072 [US4] Create tool routing logic (map intent to MCP tool) in phase2/backend/services/ai_service.py
- [ ] T073 [US4] Implement multi-tool chain handling (execute multiple tools in sequence) in phase2/backend/services/ai_service.py
- [ ] T074 [US4] Add clarifying question logic for ambiguous intents in phase2/backend/services/ai_service.py
- [ ] T075 [US4] Implement tool call execution from AI intent in phase2/backend/services/ai_service.py
- [ ] T076 [US4] Add tool response aggregation to AI response in phase2/backend/services/ai_service.py
- [ ] T077 [US4] Add error handling for AI API failures in phase2/backend/services/ai_service.py
- [ ] T078 [US4] Add graceful fallback when AI is unavailable in phase2/backend/services/ai_service.py
- [ ] T078A [US4] Implement intent confirmation for ambiguous commands (ask user to confirm before executing) in phase2/backend/services/ai_service.py
- [ ] T078B [US4] Implement exponential backoff for Gemini API rate limiting in phase2/backend/services/ai_service.py
- [ ] T078C [US4] Add user-facing error display for AI misinterpretation correction in phase2/frontend/components/Chat/MessageList.tsx
- [ ] T079 [US4] Test intent recognition accuracy with various phrasings in phase2/backend/tests/test_ai_service.py
- [ ] T080 [US4] Optimize AI response time (<3 seconds target) in phase2/backend/services/ai_service.py

**Checkpoint**: Phase 6 Complete - User Story 4 fully functional (AI correctly recognizes intents and routes to tools)

---

## Phase 7: Bonus Feature - Multi-language Support (Priority: P1) 🎯 +100 Points

**Goal**: Chatbot supports Urdu language in addition to English

**Independent Test**: Can be fully tested by sending Urdu commands and verifying the AI understands and responds in Urdu

### Implementation for Multi-language Support

- [ ] T081 [P] [BONUS] Populate Urdu translations in phase2/frontend/locales/ur.json
- [ ] T082 [P] [BONUS] Create LanguageSwitcher component in phase2/frontend/components/LanguageSwitcher.tsx
- [ ] T083 [BONUS] Add language switcher to chat page in phase2/frontend/app/chat/page.tsx
- [ ] T084 [BONUS] Implement language preference persistence in phase2/frontend/lib/api.ts
- [ ] T085 [BONUS] Configure AI to detect Urdu language in user messages in phase2/backend/services/ai_service.py
- [ ] T086 [BONUS] Add Urdu language prompt engineering for AI in phase2/backend/services/ai_service.py
- [ ] T087 [BONUS] Implement bilingual AI responses (English/Urdu based on preference) in phase2/backend/services/ai_service.py
- [ ] T088 [BONUS] Map Urdu task commands to MCP tools (e.g., "task shamil karo" → add_task) in phase2/backend/services/ai_service.py
- [ ] T089 [BONUS] Add i18n support to chat UI components using next-intl in phase2/frontend/components/Chat/MessageInput.tsx
- [ ] T090 [BONUS] Add i18n support to chat UI components using next-intl in phase2/frontend/components/Chat/MessageList.tsx
- [ ] T091 [BONUS] Test Urdu intent recognition accuracy (≥85% target) in phase2/backend/tests/test_multilang.py
- [ ] T092 [BONUS] Create Reusable Intelligence: Multi-language Subagent in .specify/agents/subagents/multilang-subagent.md
- [ ] T093 [BONUS] Create Reusable Intelligence: LanguageSwitcher Skill in .specify/agents/skills/language-switcher-skill.md

**Checkpoint**: Phase 7 Complete - Multi-language Support fully functional (+100 bonus points)

---

## Phase 8: Bonus Feature - Cloud-Native Blueprints Preparation (Priority: P1) 🎯 +200 Points Foundation

**Goal**: Prepare infrastructure for Phase IV Kubernetes deployment

**Independent Test**: Can be fully tested by verifying Docker templates and Kubernetes manifests are ready for Phase IV activation

### Implementation for Cloud-Native Blueprints Preparation

- [ ] T094 [P] [BONUS] Create Dockerfile template for frontend in phase4/docker/Dockerfile.frontend
- [ ] T095 [P] [BONUS] Create Dockerfile template for backend in phase4/docker/Dockerfile.backend
- [ ] T096 [BONUS] Add multi-stage builds to Dockerfiles for optimization in phase4/docker/
- [ ] T097 [BONUS] Create Kubernetes deployment.yaml template in phase4/kubernetes/deployment.yaml
- [ ] T098 [BONUS] Create Kubernetes service.yaml template in phase4/kubernetes/service.yaml
- [ ] T099 [BONUS] Create Kubernetes ingress.yaml template in phase4/kubernetes/ingress.yaml
- [ ] T100 [BONUS] Add resource limits and requests to Kubernetes manifests in phase4/kubernetes/
- [ ] T101 [BONUS] Add liveness and readiness probes to Kubernetes manifests in phase4/kubernetes/
- [ ] T102 [BONUS] Create ConfigMap template for environment variables in phase4/kubernetes/configmap.yaml
- [ ] T103 [BONUS] Create Secret template for sensitive data in phase4/kubernetes/secret.yaml
- [ ] T104 [BONUS] Implement graceful shutdown handling in phase2/backend/main.py
- [ ] T105 [BONUS] Add structured logging for Kubernetes compatibility in phase2/backend/config.py
- [ ] T106 [BONUS] Create Helm chart README in phase4/helm/README.md
- [ ] T107 [BONUS] Document Cloud-Native Blueprints activation checklist for Phase IV in phase4/README.md
- [ ] T108 [BONUS] Test health endpoints (/health, /ready) in phase2/backend/tests/test_health.py

**Checkpoint**: Phase 8 Complete - Cloud-Native Blueprints foundation ready (+200 bonus points preparation)

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories and bonus feature validation

- [ ] T109 [P] Update README.md with Phase III setup instructions in phase2/README.md
- [ ] T110 [P] Update QWEN.md with Phase III instructions in phase2/QWEN.md
- [ ] T111 [P] Create quickstart.md with validation test scenarios in specs/003-ai-chatbot-mcp/quickstart.md
- [ ] T112 [P] Run performance tests (verify <3s AI responses) in phase2/backend/tests/test_performance.py
- [ ] T113 [P] Run WCAG 2.1 AA accessibility audit for chat interface in phase2/frontend/__tests__/accessibility.test.ts
- [ ] T114 [P] Validate multi-language support (test English/Urdu switching and recognition)
- [ ] T115 [P] Validate Reusable Intelligence subagents work across chat features
- [ ] T116 [P] Validate Cloud-Native Blueprints templates are complete
- [ ] T117 [P] Document bonus features for judges in BONUS_FEATURES.md
- [ ] T118 [P] Code cleanup and refactoring across all stories
- [ ] T119 [P] Security hardening (JWT validation, user isolation, PII redaction in logs)
- [ ] T120 [P] Prepare demo video script (<90 seconds) showing all features and bonus points
- [ ] T121 [P] Create Phase IV activation checklist for Kubernetes deployment

**Checkpoint**: Phase 9 Complete - Project ready for submission with all bonus features documented

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - **BLOCKS all user stories**
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2)
- **Bonus Features (Phase 7-8)**: Can start after Foundational phase
- **Polish (Phase 9)**: Depends on all user stories and bonus features being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Independent (security cross-cutting)
- **User Story 3 (P1)**: Can start after Foundational (Phase 2) - Independent
- **User Story 4 (P2)**: Can start after Foundational (Phase 2) - Depends on US1 (MCP tools)

### Within Each User Story

- Models before services
- Services before endpoints
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

**Phase 1 (Setup)**:
- T001, T002, T003, T004, T005, T006, T007 can all run in parallel

**Phase 2 (Foundational)**:
- T008, T009, T010, T011, T012, T013, T014, T015, T016, T017, T018, T019, T020, T021 can all run in parallel
- T022, T023, T024 (Reusable Subagents) can run in parallel with implementation

**Phase 3 (US1 - AI Chat)**:
- T025, T026, T027, T028, T029, T030 (MCP tools) can all run in parallel
- T035, T036, T037, T038 (UI components) can all run in parallel
- T043, T044, T045 (Reusable Skills) can run in parallel with implementation

**Phase 4 (US2 - Security)**:
- T046, T047, T048, T049, T050 can run in parallel
- T053, T054 can run in parallel

**Phase 5 (US3 - Persistence)**:
- T055, T056, T057, T058, T059 (endpoints) can all run in parallel
- T063, T064, T065, T066, T067 (UI) can all run in parallel

**Phase 6 (US4 - Intent)**:
- T070, T071, T072, T073, T074, T075, T076 can all run in parallel

**Phase 7 (Bonus - Multi-language)**:
- T081, T082, T083, T084 (frontend) can all run in parallel
- T085, T086, T087, T088 (backend) can all run in parallel

**Phase 8 (Bonus - Cloud-Native)**:
- T094, T095, T096 (Docker) can all run in parallel
- T097, T098, T099, T100, T101, T102, T103 (Kubernetes) can all run in parallel

**Cross-Story Parallel**:
- Once Phase 2 completes, Phases 3-8 can run in parallel (different developers on different stories/features)

---

## Parallel Example: User Story 1 (AI Chat)

```bash
# Launch all MCP tool implementations together:
Task: "Create add_task MCP tool in phase2/backend/mcp/tasks_mcp.py"
Task: "Create get_tasks MCP tool in phase2/backend/mcp/tasks_mcp.py"
Task: "Create update_task MCP tool in phase2/backend/mcp/tasks_mcp.py"
Task: "Create delete_task MCP tool in phase2/backend/mcp/tasks_mcp.py"
Task: "Create complete_task MCP tool in phase2/backend/mcp/tasks_mcp.py"

# Launch all chat UI components together:
Task: "Create ChatWindow component in phase2/frontend/components/Chat/ChatWindow.tsx"
Task: "Create MessageList component in phase2/frontend/components/Chat/MessageList.tsx"
Task: "Create MessageInput component in phase2/frontend/components/Chat/MessageInput.tsx"
Task: "Create chat page in phase2/frontend/app/chat/page.tsx"

# Launch Reusable Intelligence creation in parallel:
Task: "Create Reusable Intelligence: ChatInterface Skill in .specify/agents/skills/chat-interface-skill.md"
Task: "Create Reusable Intelligence: MessageList Skill in .specify/agents/skills/message-list-skill.md"
Task: "Create Reusable Intelligence: MessageInput Skill in .specify/agents/skills/message-input-skill.md"
```

---

## Implementation Strategy

### MVP First (User Story 1-3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (AI Chat with MCP tools)
4. Complete Phase 4: User Story 2 (Security)
5. Complete Phase 5: User Story 3 (Conversation Persistence)
6. **STOP and VALIDATE**: Test MVP (AI chat + security + persistence)
7. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 (AI Chat) → Test independently → Deploy/Demo
3. Add User Story 2 (Security) → Test independently → Deploy/Demo
4. Add User Story 3 (Persistence) → Test independently → Deploy/Demo (MVP!)
5. Add User Story 4 (Intent Recognition) → Test independently → Deploy/Demo
6. Add Phase 7: Multi-language Support → Test independently → Deploy/Demo (+100 points)
7. Add Phase 8: Cloud-Native Preparation → Validate templates → Deploy/Demo (+200 points foundation)
8. Complete Phase 9: Polish & Bonus Feature Validation

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (MCP Tools + Chat UI)
   - Developer B: User Story 2 (Security) + User Story 3 (Persistence)
   - Developer C: User Story 4 (Intent Recognition)
   - Developer D: Phase 7 (Multi-language Support)
   - Developer E: Phase 8 (Cloud-Native Blueprints)
3. Stories complete and integrate independently
4. Team reconvenes for Phase 9: Polish & Bonus Feature Validation

### Bonus Features Implementation

**Multi-language Support (+100 points)**:
- T081-T093: Complete implementation in Phase 7
- Urdu translations, language switcher, AI Urdu detection, bilingual responses
- Test ≥85% intent recognition accuracy for Urdu

**Reusable Intelligence (+200 points)**:
- Phase 2: T022, T023, T024 (MCP Tool, AI Service, Chat Service subagents)
- Phase 3: T043, T044, T045 (ChatInterface, MessageList, MessageInput skills)
- Phase 5: T069 (Conversation Service subagent)
- Phase 7: T092, T093 (Multi-language subagent, LanguageSwitcher skill)
- Phase 9: T115 (Validate subagents work across features)

**Cloud-Native Blueprints (+200 points)**:
- Phase 2: T020, T021 (Health endpoints, env-based config)
- Phase 8: T094-T108 (Docker templates, Kubernetes manifests, graceful shutdown)
- Phase 9: T116, T121 (Validate templates, Phase IV activation checklist)

---

## Summary

- **Total Tasks**: 121
- **Phase 1 (Setup)**: 7 tasks
- **Phase 2 (Foundational)**: 17 tasks
- **Phase 3 (US1 - AI Chat)**: 21 tasks
- **Phase 4 (US2 - Security)**: 9 tasks
- **Phase 5 (US3 - Persistence)**: 15 tasks
- **Phase 6 (US4 - Intent)**: 11 tasks
- **Phase 7 (Bonus - Multi-language)**: 13 tasks
- **Phase 8 (Bonus - Cloud-Native)**: 15 tasks
- **Phase 9 (Polish)**: 13 tasks

**Bonus Points Available**: +500 (+100 Multi-language + +200 Reusable Intelligence + +200 Cloud-Native Blueprints foundation)

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- [BONUS] label marks bonus feature tasks
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
- **Security First**: User Story 2 (MCP Security) must be validated before deployment
- **Bonus Validation**: All bonus features must be documented and demonstrated in demo video
