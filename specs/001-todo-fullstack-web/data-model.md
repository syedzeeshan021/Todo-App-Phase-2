# Data Model: Todo Full-Stack Web Application

## Entities

### User
- **Fields**:
  - id (UUID/Integer): Unique identifier for the user
  - email (String): User's email address (unique, required)
  - name (String): User's display name (optional)
  - password_hash (String): Hashed password (required, stored securely)
  - created_at (DateTime): Timestamp when user account was created
  - updated_at (DateTime): Timestamp when user account was last updated
- **Relationships**:
  - Has many: tasks (one user can have many tasks)
- **Validation rules**:
  - Email must be valid email format
  - Password must meet security requirements (min 8 chars, mixed case, numbers, special chars)
  - Email must be unique across all users

### Task
- **Fields**:
  - id (UUID/Integer): Unique identifier for the task
  - user_id (UUID/Integer): Foreign key to the user who owns this task (required)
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

## Relationships
- **User to Task**: One-to-many relationship (one user can have many tasks)
- **Foreign Keys**: Task.user_id references User.id

## State Transitions
- **Task Completion**: A task can transition from incomplete (completed=false) to complete (completed=true) and vice versa
- **Task Creation**: A task is created with completed=false by default
- **Task Deletion**: A task can be deleted by its owner, removing it permanently from the system

## Indexes
- **tasks.user_id**: Index on the user_id column for efficient filtering by user
- **tasks.completed**: Index on the completed column for efficient filtering by completion status
- **users.email**: Index on the email column for efficient lookup during authentication

## Constraints
- **User Isolation**: All task operations must be filtered by the authenticated user's ID
- **Data Integrity**: Referential integrity enforced through foreign key constraints
- **Access Control**: Only the user who owns a task can access, modify, or delete it