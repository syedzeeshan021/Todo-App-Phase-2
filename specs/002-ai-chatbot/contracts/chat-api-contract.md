# API Contract: Chat Endpoint for AI-Powered Todo Chatbot

## Overview

This document specifies the API contract for the chat endpoint that enables natural language interaction with the todo management system. The endpoint integrates with Google Gemini API to process user commands and executes appropriate task operations.

## Base URL

All endpoints are relative to: `{api_base_url}/api/users/{user_id}`

## Authentication

All endpoints require a valid JWT token in the Authorization header:
```
Authorization: Bearer {jwt_token}
```

The JWT token must be issued by Better Auth and contain the user's identity. The system validates that the user_id in the URL matches the user_id in the JWT token.

## Endpoints

### POST /chat

Process a natural language message from the user and return an appropriate response with any tool calls needed.

#### Request

**Headers:**
- `Authorization: Bearer {valid_jwt_token}` (required)
- `Content-Type: application/json` (required)

**Body:**
```json
{
  "message": "Natural language command from user",
  "conversation_id": "Optional conversation ID to continue existing conversation"
}
```

**Parameters:**
- `message` (string, required): The user's natural language input (1-1000 characters)
- `conversation_id` (string, optional): UUID of existing conversation to continue

#### Response

**Success Response (200 OK):**
```json
{
  "id": "message_id",
  "conversation_id": "conversation_uuid",
  "message": "Response from AI to user",
  "tool_calls": [
    {
      "name": "add_task|list_tasks|update_task|complete_task|delete_task",
      "arguments": {
        "title": "Task title",
        "description": "Task description",
        "task_id": "Task UUID",
        "status": "pending|completed|all",
        "completed": true|false
      }
    }
  ],
  "timestamp": "ISO 8601 timestamp"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid request format, message too long, or invalid conversation_id
- `401 Unauthorized`: Invalid or expired JWT token
- `403 Forbidden`: User attempting to access another user's chat endpoint
- `404 Not Found`: User_id does not exist
- `500 Internal Server Error`: Server error during AI processing

#### Example Requests

**Add Task:**
```
POST /api/users/123e4567-e89b-12d3-a456-426614174000/chat
Authorization: Bearer <valid_token>
Content-Type: application/json

{
  "message": "Add task buy groceries tomorrow"
}
```

**Response:**
```json
{
  "id": "msg-abc123",
  "conversation_id": "conv-def456",
  "message": "I've added the task 'buy groceries' to your list.",
  "tool_calls": [
    {
      "name": "add_task",
      "arguments": {
        "title": "buy groceries",
        "description": "Added via chatbot",
        "due_date": "tomorrow"
      }
    }
  ],
  "timestamp": "2026-02-14T10:30:00Z"
}
```

**List Tasks:**
```
POST /api/users/123e4567-e89b-12d3-a456-426614174000/chat
Authorization: Bearer <valid_token>
Content-Type: application/json

{
  "message": "Show me my pending tasks"
}
```

**Response:**
```json
{
  "id": "msg-xyz789",
  "conversation_id": "conv-def456",
  "message": "Here are your pending tasks:",
  "tool_calls": [
    {
      "name": "list_tasks",
      "arguments": {
        "status": "pending"
      }
    }
  ],
  "timestamp": "2026-02-14T10:31:00Z"
}
```

### GET /conversations

Retrieve a list of conversations for the authenticated user.

#### Request

**Headers:**
- `Authorization: Bearer {valid_jwt_token}` (required)

#### Response

**Success Response (200 OK):**
```json
{
  "conversations": [
    {
      "id": "conversation_uuid",
      "title": "Conversation title",
      "created_at": "ISO 8601 timestamp",
      "updated_at": "ISO 8601 timestamp"
    }
  ]
}
```

### GET /conversations/{conversation_id}/messages

Retrieve messages from a specific conversation.

#### Request

**Headers:**
- `Authorization: Bearer {valid_jwt_token}` (required)

#### Response

**Success Response (200 OK):**
```json
{
  "messages": [
    {
      "id": "message_uuid",
      "sender_type": "user|ai",
      "content": "Message content",
      "created_at": "ISO 8601 timestamp",
      "tool_calls": [],
      "tool_responses": {}
    }
  ]
}
```

## MCP Tools Contract

The AI agent will call these tools based on user requests:

### add_task
- **Purpose**: Create a new task
- **Arguments**: `{title: string, description?: string}`
- **Returns**: `{success: boolean, task: TaskObject, message: string}`

### list_tasks
- **Purpose**: Retrieve user's tasks
- **Arguments**: `{status?: "all|pending|completed"}`
- **Returns**: `{tasks: [TaskObject], count: number, message: string}`

### update_task
- **Purpose**: Update an existing task
- **Arguments**: `{task_id: string, title?: string, description?: string}`
- **Returns**: `{success: boolean, task: TaskObject, message: string}`

### complete_task
- **Purpose**: Mark a task as complete/incomplete
- **Arguments**: `{task_id: string, completed: boolean}`
- **Returns**: `{success: boolean, task: TaskObject, message: string}`

### delete_task
- **Purpose**: Delete a task
- **Arguments**: `{task_id: string}`
- **Returns**: `{success: boolean, message: string}`

## Security Considerations

1. All requests must include a valid JWT token
2. User isolation: Users can only access their own conversations
3. Input sanitization: All user inputs are validated and sanitized
4. Rate limiting: API endpoints are subject to rate limiting to prevent abuse
5. Token validation: JWT tokens are validated for authenticity and expiration

## Performance Requirements

- API response time: <1000ms for chat endpoint (due to AI processing)
- Tool execution time: <200ms for each tool operation
- Conversation history retrieval: <300ms
- Support for 100 concurrent users