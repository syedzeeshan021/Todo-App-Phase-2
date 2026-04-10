# Data Model: Todo App Specification Refinement

**Date**: 2026-04-11
**Feature**: 001-spec-refinement
**Database**: Neon Serverless PostgreSQL

---

## Modified Entities

### Task (MODIFIED)

Existing `tasks` table receives new columns and indexes.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT (PK) | PRIMARY KEY, AUTO_INCREMENT | Unique task identifier |
| user_id | BIGINT (FK) | NOT NULL, REFERENCES users(id) | Task owner |
| title | VARCHAR(255) | NOT NULL | Task title |
| description | TEXT | NULL | Task description |
| completed | BOOLEAN | NOT NULL, DEFAULT FALSE | Completion status |
| **priority** | **ENUM('none','low','medium','high')** | **NOT NULL, DEFAULT 'none'** | **Task priority level** |
| **due_date** | **TIMESTAMPTZ** | **NULL** | **Optional deadline (UTC)** |
| **is_archived** | **BOOLEAN** | **NOT NULL, DEFAULT FALSE** | **Archival flag (auto-set after 90 days post-completion)** |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Creation timestamp |
| updated_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Last modification timestamp (used for optimistic locking EC-001) |

**Indexes**:
- `idx_tasks_user_id` ON `tasks(user_id)` — user isolation queries
- `idx_tasks_completed` ON `tasks(completed)` — status filtering
- `idx_tasks_user_completed` ON `tasks(user_id, completed)` — composite filtered queries
- **`idx_tasks_priority` ON `tasks(priority)` — priority sorting/filtering**
- **`idx_tasks_due_date` ON `tasks(due_date)` — due date sorting/filtering**
- **`idx_tasks_is_archived` ON `tasks(is_archived)` — archival filtering**

**Validation Rules**:
- `title` must be 1-255 characters, non-whitespace
- `priority` must be one of: `none`, `low`, `medium`, `high`
- `due_date` if provided, must be a valid ISO 8601 datetime
- Max 1,000 active (non-archived) tasks per user — enforced at INSERT time

**State Transitions**:
- `completed = FALSE` → `completed = TRUE`: Sets `completed_at` internally (tracked via `updated_at`)
- `completed = TRUE` + 90 days elapsed → `is_archived = TRUE`: Lazy archival on fetch

---

### RateLimit (NEW — logical model, in-memory storage)

Not a database table. In-memory sliding window state managed by middleware.

| Field | Type | Description |
|-------|------|-------------|
| key | STRING | Composite: `{endpoint}:{identifier}` (e.g., `login:user@example.com`) |
| attempts | INTEGER | Count of attempts in current window |
| window_start | TIMESTAMP | Start of current sliding window |
| cooldown_multiplier | INTEGER | Exponential backoff factor (1, 2, 4, 8...) |

**Lifecycle**: In-memory only; resets on backend restart. For production scaling, migrate to Redis-backed storage.

---

## New Entities

### Category (NEW)

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | BIGINT (PK) | PRIMARY KEY, AUTO_INCREMENT | Unique category identifier |
| name | VARCHAR(100) | NOT NULL | Category name |
| user_id | BIGINT (FK) | NOT NULL, REFERENCES users(id) | Category owner (per-user categories) |
| created_at | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() | Creation timestamp |

**Indexes**:
- `idx_categories_user_id` ON `categories(user_id)` — user isolation
- `idx_categories_user_name` ON `categories(user_id, name)` — uniqueness per user

**Constraints**:
- Unique constraint on `(user_id, name)` — no duplicate category names per user
- `name` must be 1-100 characters, non-whitespace

---

### TaskCategory (NEW — Junction Table)

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| task_id | BIGINT (FK) | NOT NULL, REFERENCES tasks(id) ON DELETE CASCADE | Task reference |
| category_id | BIGINT (FK) | NOT NULL, REFERENCES categories(id) ON DELETE CASCADE | Category reference |

**Primary Key**: Composite `(task_id, category_id)`

**Indexes**:
- `idx_task_categories_category_id` ON `task_categories(category_id)` — reverse lookup (tasks in category)

---

## Relationships

```
users (1) ────< tasks (N)                    (existing)
users (1) ────< categories (N)               (new)
tasks (N) ────< task_categories (N:M) >─── categories (N)  (new)
```

- A user has many tasks (owned via `user_id`)
- A user has many categories (owned via `user_id`)
- A task can belong to many categories
- A category can contain many tasks
- All relationships enforce user ownership (tasks and categories must share the same `user_id` — validated at application level)

---

## SQLModel Model Definitions (Reference)

```python
# models.py (additions)

import enum
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional

class Priority(str, enum.Enum):
    none = "none"
    low = "low"
    medium = "medium"
    high = "high"

class Task(SQLModel, table=True):
    __tablename__ = "tasks"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    title: str = Field(max_length=255)
    description: Optional[str] = None
    completed: bool = Field(default=False)
    priority: Priority = Field(default=Priority.none)
    due_date: Optional[datetime] = None
    is_archived: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    categories: list["Category"] = Relationship(back_populates="tasks", link_model="TaskCategory")

class Category(SQLModel, table=True):
    __tablename__ = "categories"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    user_id: int = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    tasks: list["Task"] = Relationship(back_populates="categories", link_model="TaskCategory")

class TaskCategory(SQLModel, table=True):
    __tablename__ = "task_categories"
    
    task_id: int = Field(foreign_key="tasks.id", primary_key=True)
    category_id: int = Field(foreign_key="categories.id", primary_key=True)
```

---

## Migration Notes

1. **ALTER TABLE tasks** ADD COLUMN `priority` ENUM with default 'none'
2. **ALTER TABLE tasks** ADD COLUMN `due_date` TIMESTAMPTZ NULL
3. **ALTER TABLE tasks** ADD COLUMN `is_archived` BOOLEAN DEFAULT FALSE
4. **CREATE TABLE categories** with indexes
5. **CREATE TABLE task_categories** with composite PK and indexes
6. **CREATE INDEX** on `tasks(priority)`, `tasks(due_date)`, `tasks(is_archived)`
7. **Backfill**: All existing tasks get `priority = 'none'`, `due_date = NULL`, `is_archived = FALSE`
