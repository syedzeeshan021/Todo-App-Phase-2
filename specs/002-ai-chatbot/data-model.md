# Data Model: AI-Powered Todo Chatbot

## Entities

### User (Extended from Phase II)
- **Fields**:
  - id (UUID): Unique identifier for the user (primary key)
  - email (String): User's email address (unique, required)
  - name (String): User's display name (optional)
  - password_hash (String): Hashed password (required, stored securely)
  - created_at (DateTime): Timestamp when user account was created
  - updated_at (DateTime): Timestamp when user account was last updated
- **Relationships**:
  - Has many: tasks (one user can have many tasks)
  - Has many: conversations (one user can have many conversations)
- **Validation rules**:
  - Email must be valid email format
  - Password must meet security requirements (min 8 chars, mixed case, numbers, special chars)
  - Email must be unique across all users

### Task (From Phase II - Unchanged)
- **Fields**:
  - id (UUID): Unique identifier for the task (primary key)
  - user_id (UUID): Foreign key to the user who owns this task (required)
  - title (String): Task title (required, 1-200 characters)
  - description (Text): Optional task description (max 1000 characters)
  - completed (Boolean): Whether the task is completed (default: false)
  - created_at (DateTime): Timestamp when task was created
  - updated_at (DateTime): Timestamp when task was last updated
- **Relationships**:
  - Belongs to: user (each task belongs to one user)
- **Validation rules**:
  - Title is required and must be between 1-200 characters
  - Description is optional and must be max 1000 characters
  - user_id must reference an existing user
  - Only the owning user can modify the task

### Conversation (New for Phase III)
- **Fields**:
  - id (UUID): Unique identifier for the conversation (primary key)
  - user_id (UUID): Foreign key to the user who owns this conversation (required)
  - title (String): Conversation title (optional, auto-generated from first message if not provided)
  - created_at (DateTime): Timestamp when conversation was created
  - updated_at (DateTime): Timestamp when conversation was last updated
- **Relationships**:
  - Belongs to: user (each conversation belongs to one user)
  - Has many: messages (one conversation can have many messages)
- **Validation rules**:
  - user_id must reference an existing user
  - Only the owning user can access or modify the conversation

### Message (New for Phase III)
- **Fields**:
  - id (UUID): Unique identifier for the message (primary key)
  - conversation_id (UUID): Foreign key to the conversation this message belongs to (required)
  - sender_type (String): Type of sender ('user' or 'ai') (required)
  - content (Text): Message content (required, max 5000 characters)
  - created_at (DateTime): Timestamp when message was created
  - tool_calls (JSON): Optional tool calls made by AI (stored as JSON)
  - tool_responses (JSON): Optional responses from tools (stored as JSON)
- **Relationships**:
  - Belongs to: conversation (each message belongs to one conversation)
- **Validation rules**:
  - conversation_id must reference an existing conversation
  - sender_type must be either 'user' or 'ai'
  - content is required and must be max 5000 characters
  - Only the conversation owner can access the message

## Relationships
- **User to Task**: One-to-many relationship (one user can have many tasks)
- **User to Conversation**: One-to-many relationship (one user can have many conversations)
- **Conversation to Message**: One-to-many relationship (one conversation can have many messages)
- **Foreign Keys**: Task.user_id references User.id, Conversation.user_id references User.id, Message.conversation_id references Conversation.id

## State Transitions
- **Task Completion**: A task can transition from incomplete (completed=false) to complete (completed=true) and vice versa
- **Task Creation**: A task is created with completed=false by default
- **Task Deletion**: A task can be deleted by its owner, removing it permanently from the system
- **Message Creation**: A message is created when a user sends a message or AI responds

## Indexes
- **tasks.user_id**: Index on the user_id column for efficient filtering by user
- **tasks.completed**: Index on the completed column for efficient filtering by completion status
- **users.email**: Index on the email column for efficient lookup during authentication
- **conversations.user_id**: Index on the user_id column for efficient filtering by user
- **messages.conversation_id**: Index on the conversation_id column for efficient message retrieval by conversation
- **messages.created_at**: Index on the created_at column for chronological ordering

## Constraints
- **User Isolation**: All operations must be filtered by the authenticated user's ID
- **Data Integrity**: Referential integrity enforced through foreign key constraints
- **Access Control**: Only the user who owns a task, conversation, or message can access, modify, or delete it
- **Conversation Continuity**: Messages must be properly associated with conversations to maintain context