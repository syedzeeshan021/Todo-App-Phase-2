# API Contracts: Todo Full-Stack Web Application

## Authentication Endpoints

### POST /api/auth/signup
Register a new user account
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "SecurePassword123!",
    "name": "John Doe"
  }
  ```
- **Response (201)**:
  ```json
  {
    "id": "uuid-string",
    "email": "user@example.com",
    "name": "John Doe",
    "created_at": "2023-01-01T00:00:00Z"
  }
  ```
- **Response (400)**: Validation error
- **Response (409)**: Email already exists

### POST /api/auth/signin
Authenticate a user and return JWT token
- **Request Body**:
  ```json
  {
    "email": "user@example.com",
    "password": "SecurePassword123!"
  }
  ```
- **Response (200)**:
  ```json
  {
    "access_token": "jwt-token-string",
    "token_type": "bearer",
    "user": {
      "id": "uuid-string",
      "email": "user@example.com",
      "name": "John Doe"
    }
  }
  ```
- **Response (401)**: Invalid credentials

### POST /api/auth/logout
Logout the current user
- **Headers**: Authorization: Bearer {token}
- **Response (200)**: Success message

## Task Management Endpoints

### GET /api/users/{user_id}/tasks
Retrieve all tasks for a specific user
- **Headers**: Authorization: Bearer {token}
- **Query Parameters**:
  - status: "all", "pending", "completed" (default: "all")
  - sort: "created", "title", "due_date" (default: "created")
  - limit: number (default: 50, max: 100)
  - offset: number (default: 0)
- **Response (200)**:
  ```json
  {
    "tasks": [
      {
        "id": "uuid-string",
        "user_id": "uuid-string",
        "title": "Task title",
        "description": "Task description",
        "completed": false,
        "created_at": "2023-01-01T00:00:00Z",
        "updated_at": "2023-01-01T00:00:00Z"
      }
    ],
    "total_count": 10,
    "limit": 50,
    "offset": 0
  }
  ```
- **Response (401)**: Unauthorized
- **Response (404)**: User not found

### POST /api/users/{user_id}/tasks
Create a new task for a user
- **Headers**: Authorization: Bearer {token}
- **Request Body**:
  ```json
  {
    "title": "New task title",
    "description": "Task description (optional)"
  }
  ```
- **Response (201)**:
  ```json
  {
    "id": "uuid-string",
    "user_id": "uuid-string",
    "title": "New task title",
    "description": "Task description (optional)",
    "completed": false,
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-01-01T00:00:00Z"
  }
  ```
- **Response (400)**: Validation error
- **Response (401)**: Unauthorized

### GET /api/users/{user_id}/tasks/{task_id}
Retrieve a specific task for a user
- **Headers**: Authorization: Bearer {token}
- **Response (200)**:
  ```json
  {
    "id": "uuid-string",
    "user_id": "uuid-string",
    "title": "Task title",
    "description": "Task description",
    "completed": false,
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-01-01T00:00:00Z"
  }
  ```
- **Response (401)**: Unauthorized
- **Response (404)**: Task not found

### PUT /api/users/{user_id}/tasks/{task_id}
Update an existing task for a user
- **Headers**: Authorization: Bearer {token}
- **Request Body**:
  ```json
  {
    "title": "Updated task title",
    "description": "Updated task description"
  }
  ```
- **Response (200)**:
  ```json
  {
    "id": "uuid-string",
    "user_id": "uuid-string",
    "title": "Updated task title",
    "description": "Updated task description",
    "completed": false,
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-01-02T00:00:00Z"
  }
  ```
- **Response (400)**: Validation error
- **Response (401)**: Unauthorized
- **Response (404)**: Task not found

### PATCH /api/users/{user_id}/tasks/{task_id}/complete
Toggle the completion status of a task
- **Headers**: Authorization: Bearer {token}
- **Request Body**:
  ```json
  {
    "completed": true
  }
  ```
- **Response (200)**:
  ```json
  {
    "id": "uuid-string",
    "user_id": "uuid-string",
    "title": "Task title",
    "description": "Task description",
    "completed": true,
    "created_at": "2023-01-01T00:00:00Z",
    "updated_at": "2023-01-02T00:00:00Z"
  }
  ```
- **Response (401)**: Unauthorized
- **Response (404)**: Task not found

### DELETE /api/users/{user_id}/tasks/{task_id}
Delete a task for a user
- **Headers**: Authorization: Bearer {token}
- **Response (200)**: Success message
- **Response (401)**: Unauthorized
- **Response (404)**: Task not found