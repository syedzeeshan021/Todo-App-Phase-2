# Feature Specification: AI-Powered Todo Chatbot

**Feature Branch**: `002-ai-chatbot`
**Created**: 2026-02-14
**Status**: Draft
**Input**: User description: "Phase III: AI-Powered Todo Chatbot Project Description: Extend the Phase II full-stack web application with a natural-language conversational interface that manages the user's todo list via AI agent + MCP tools. Reuse existing FastAPI backend, Neon DB, JWT auth, and task CRUD logic. Target Audience: Users who prefer voice/text chat over UI buttons for task management. Focus: Implement full conversational CRUD for Basic Level features using OpenAI ChatKit (frontend) + OpenAI Agents SDK + Official MCP SDK (backend). Agent must call tools to add/list/update/complete/delete tasks based on natural language input. Key User Journeys: - Logged-in user opens chat interface → sends 'Add task buy groceries tomorrow' - AI confirms and adds task via add_task tool - User says 'Show my pending tasks' → agent calls list_tasks(status='pending') - User says 'Mark task 3 as done' → complete_task - Conversation persists across messages/sessions via DB - Handles errors gracefully (task not found, unauthorized, etc.) Requirements: - Stateless /api/{user_id}/chat endpoint (POST message → returns AI response + tool_calls) - MCP server exposing 5 tools: add_task, list_tasks, update_task, complete_task, delete_task (exact params from hackathon spec) - Conversation & Message models in DB for history - OpenAI ChatKit UI integration (domain allowlisted) - Reuse existing JWT verification - Agent behavior: confirm actions, handle multi-tool chains if needed Success Criteria: - Natural language commands for all 5 basic features work reliably - User isolation enforced (only own tasks visible/modifiable) - Conversations resume after refresh/server restart - Demo shows 8–10 example interactions (add, list filtered, update, complete, delete) - No hallucinated actions; always calls correct tool or asks for clarification Acceptance Criteria: (detail per tool + chat flow, similar to Phase II) Constraints: - 100% spec-driven: refine until Qwen Code generates correct code - Tech: OpenAI ChatKit (frontend), OpenAI Agents SDK, Official MCP SDK, existing FastAPI/SQLModel/Neon - No manual coding - Prepare for Phase IV Kubernetes (stateless design) Not Building in Phase III: - Advanced features (recurring, due dates, priorities) → Phase V - Voice input, Urdu support (bonuses) - Full event-driven/Kafka (Phase V)"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Natural Language Task Creation (Priority: P1)

As a logged-in user, I can speak or type natural language commands like "Add task buy groceries tomorrow" to create a new task, so that I can quickly add items to my todo list without navigating UI elements.

**Why this priority**: This is the foundational functionality that enables users to add tasks via chat interface, which is the core value proposition of the AI chatbot.

**Independent Test**: Can be fully tested by sending a natural language command to add a task and verifying the task is created in the system, delivering the core value of voice/text-based task creation.

**Acceptance Scenarios**:

1. **Given** I am a logged-in user in the chat interface, **When** I send "Add task buy groceries tomorrow", **Then** the AI confirms and creates a task titled "buy groceries" with appropriate due date and adds it to my list.
2. **Given** I am a logged-in user with existing tasks, **When** I send "Create task call mom at 5pm", **Then** the AI creates a new task with title "call mom" and due time "5pm".

---

### User Story 2 - Natural Language Task Listing (Priority: P1)

As a logged-in user, I can ask for my tasks using natural language like "Show my pending tasks" or "What are my tasks for today?", so that I can view my task list without clicking UI buttons.

**Why this priority**: This is the core functionality that allows users to see their tasks via the chat interface, which is essential for the chatbot's value proposition.

**Independent Test**: Can be fully tested by sending a natural language command to list tasks and verifying the correct tasks are returned, delivering the core value of voice/text-based task viewing.

**Acceptance Scenarios**:

1. **Given** I am a logged-in user with pending tasks, **When** I send "Show my pending tasks", **Then** the AI returns only my incomplete tasks.
2. **Given** I am a logged-in user with completed tasks, **When** I send "Show my completed tasks", **Then** the AI returns only my completed tasks.

---

### User Story 3 - Natural Language Task Updates (Priority: P2)

As a logged-in user, I can update my tasks using natural language like "Change task 3 to 'buy milk and bread'", so that I can modify task details without navigating UI elements.

**Why this priority**: Allows users to maintain accurate task information through the chat interface, improving the utility of the system.

**Independent Test**: Can be fully tested by sending a natural language command to update a task and verifying the changes are reflected, delivering the value of task maintenance via chat.

**Acceptance Scenarios**:

1. **Given** I am a logged-in user with existing tasks, **When** I send "Update task 1 to 'buy groceries online'", **Then** the AI updates the task title and confirms the change.
2. **Given** I am a logged-in user editing a task, **When** I send "Change description of task 2 to 'high priority item'", **Then** the AI updates the task description and confirms the change.

---

### User Story 4 - Natural Language Task Completion (Priority: P2)

As a logged-in user, I can mark tasks as complete using natural language like "Mark task 3 as done" or "Complete 'buy groceries'", so that I can track my progress through the chat interface.

**Why this priority**: Completion tracking is essential for the todo app concept, allowing users to mark progress and focus on remaining tasks via the chat interface.

**Independent Test**: Can be fully tested by sending a natural language command to mark a task as complete and verifying the status updates, delivering the value of progress tracking via chat.

**Acceptance Scenarios**:

1. **Given** I am a logged-in user with pending tasks, **When** I send "Mark task 3 as done", **Then** the AI marks the task as completed and confirms the change.
2. **Given** I am a logged-in user with pending tasks, **When** I send "Complete the 'buy groceries' task", **Then** the AI finds and marks the task as completed.

---

### User Story 5 - Natural Language Task Deletion (Priority: P2)

As a logged-in user, I can delete tasks using natural language like "Delete task 3" or "Remove 'buy groceries'", so that I can clean up my task list through the chat interface.

**Why this priority**: Allows users to remove irrelevant tasks through the chat interface, maintaining focus on relevant items.

**Independent Test**: Can be fully tested by sending a natural language command to delete a task and verifying it's removed, delivering the value of task management via chat.

**Acceptance Scenarios**:

1. **Given** I am a logged-in user with existing tasks, **When** I send "Delete task 3", **Then** the AI removes the task and confirms deletion.
2. **Given** I am a logged-in user with specific tasks, **When** I send "Remove the 'buy groceries' task", **Then** the AI finds and deletes the task.

---

### User Story 6 - Conversation Continuity (Priority: P1)

As a user, I can continue my conversation with the AI after refreshing the page or returning later, so that I maintain context and continuity in my task management workflow.

**Why this priority**: Essential for a good user experience - users need to be able to return to their conversations without losing context.

**Independent Test**: Can be fully tested by starting a conversation, refreshing the page, and resuming the conversation with context preserved.

**Acceptance Scenarios**:

1. **Given** I have an ongoing conversation with the AI, **When** I refresh the page, **Then** I can continue the conversation where I left off.
2. **Given** I had a conversation with the AI yesterday, **When** I return today, **Then** I can ask about tasks from our previous conversation.

---

### User Story 7 - Multi-User Isolation in Chat (Priority: P1)

As any user, I cannot access or modify another user's tasks through the chat interface, so that my personal information remains private and secure.

**Why this priority**: Security and privacy are fundamental requirements for any multi-user system. Without proper isolation, the application is unusable.

**Independent Test**: Can be fully tested by attempting to access another user's tasks via chat commands and verifying access is denied, delivering the core value of data security.

**Acceptance Scenarios**:

1. **Given** I am a logged-in user, **When** I attempt to access another user's tasks via chat commands, **Then** I receive an unauthorized access error and cannot view the other user's tasks.
2. **Given** I am a logged-in user, **When** I attempt to modify another user's task via chat commands, **Then** I receive an unauthorized access error and the task remains unchanged.

### Edge Cases

- What happens when a user sends an ambiguous command that could match multiple tasks?
- How does the system handle expired authentication tokens during chat operations?
- What occurs when a user attempts to modify a task that no longer exists?
- How does the system handle network interruptions during chat operations?
- What happens when the AI misinterprets a user's natural language command?
- How does the system handle multiple simultaneous chat messages from the same user?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST allow users to create tasks via natural language commands (e.g., "Add task buy groceries")
- **FR-002**: System MUST allow users to list tasks via natural language commands (e.g., "Show my pending tasks")
- **FR-003**: System MUST allow users to update tasks via natural language commands (e.g., "Change task 3 title to 'buy milk'")
- **FR-004**: System MUST allow users to mark tasks complete/incomplete via natural language commands (e.g., "Mark task 3 done")
- **FR-005**: System MUST allow users to delete tasks via natural language commands (e.g., "Delete task 3")
- **FR-006**: System MUST validate JWT tokens from chat requests and enforce user isolation
- **FR-007**: System MUST persist conversation history in the database with proper user associations
- **FR-008**: System MUST handle ambiguous user commands by asking for clarification with relevant context (e.g., "Which task would you like to mark as done? Here are your recent tasks: ...")
- **FR-009**: System MUST reuse existing task CRUD logic from Phase II implementation
- **FR-010**: System MUST expose MCP tools that validate JWT + user_id before processing requests
- **FR-011**: System MUST integrate with Google Gemini API for intent recognition and natural language processing (replacing OpenAI Agents SDK)
- **FR-012**: System MUST maintain conversation state across page refreshes and sessions
- **FR-013**: System MUST limit conversation history sent to AI to last 10-20 messages or 4000-8000 tokens to manage costs and performance
- **FR-014**: System MUST use Better Auth JWT tokens passed in Authorization header for authentication
- **FR-015**: System MUST return structured responses from /api/{user_id}/chat endpoint with message text, tool_calls array, and conversation metadata

### Key Entities

- **Conversation**: Represents a chat session with message history, associated with a specific user
- **Message**: Represents an individual message in a conversation (user input or AI response), with timestamp and metadata
- **MCP Tool**: Represents a function that the AI agent can call to perform specific actions (add_task, list_tasks, etc.)

## Clarifications

### Session 2026-02-14

- Q: Which AI model should be used for the agent? → A: Google Gemini API (free tier) instead of OpenAI
- Q: What is the expected conversation history length? → A: Last 10-20 messages or 4000-8000 tokens
- Q: How should frontend handle authentication? → A: Pass JWT in Authorization header using Better Auth
- Q: How should agent handle ambiguous commands? → A: Ask clarifying questions with relevant context
- Q: What is the exact response format for chat endpoint? → A: JSON with message text, tool_calls array, and conversation metadata

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can add tasks via natural language with 90% accuracy (correct action taken)
- **SC-002**: All 5 Basic Level features work reliably through natural language commands
- **SC-003**: User isolation is enforced: Users can only access/modify their own tasks via chat
- **SC-004**: Conversations persist across page refreshes and browser sessions
- **SC-005**: AI correctly asks for clarification when user commands are ambiguous
- **SC-006**: The system handles 8-10 example interactions demonstrating all 5 basic features
- **SC-007**: No hallucinated actions occur; AI always calls correct tool or asks for clarification
- **SC-008**: Chat interface is responsive and accessible on both mobile and desktop