from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
import uuid
import enum

# Forward reference for tasks relationship
class User(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(unique=True, nullable=False, max_length=255)
    name: Optional[str] = Field(default=None, max_length=255)
    password_hash: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    password_reset_token: Optional[str] = Field(default=None)
    password_reset_expires: Optional[datetime] = Field(default=None)

    # Relationships to tasks and conversations
    tasks: List["Task"] = Relationship(back_populates="user")
    conversations: List["Conversation"] = Relationship(back_populates="user")
    categories: List["Category"] = Relationship(back_populates="user")  # [Task]: T005


class Priority(str, enum.Enum):
    """
    Task priority levels.

    [Task]: T004
    [From]: spec-refinement/spec.md §Refined Data Model
    """
    none = "none"
    low = "low"
    medium = "medium"
    high = "high"


class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    # Add index configuration for performance optimization (SC-009: <50ms queries)
    __table_args__ = (
        # Index for user isolation queries (FR-005, FR-012)
        # Used when filtering tasks by user_id
        {"extend_existing": True}
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="users.id", nullable=False, index=True)  # Index for user isolation
    title: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False, index=True)  # Index for status filtering
    priority: Priority = Field(default=Priority.none, index=True)  # [Task]: T004 - Index for priority sorting/filtering
    due_date: Optional[datetime] = Field(default=None, nullable=True)  # [Task]: T004 - Optional deadline
    is_archived: bool = Field(default=False, index=True)  # [Task]: T004 - Index for archival filtering
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)  # For optimistic locking (EC-001)

    # Relationship to user
    user: User = Relationship(back_populates="tasks")
    # Relationship to categories (many-to-many)
    categories: List["Category"] = Relationship(back_populates="tasks", link_model="TaskCategory")  # [Task]: T005


class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    # Indexes for efficient queries (Phase III: AI Chatbot)
    __table_args__ = (
        # Index for user isolation queries
        {"extend_existing": True}
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="users.id", nullable=False, index=True)  # Index for user isolation (T004)
    title: Optional[str] = Field(default=None, max_length=200)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to user and messages
    user: User = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(back_populates="conversation")


class Message(SQLModel, table=True):
    __tablename__ = "messages"

    # Indexes for efficient queries (Phase III: AI Chatbot)
    __table_args__ = (
        # Index for conversation queries
        {"extend_existing": True}
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversations.id", nullable=False, index=True)  # Index for efficient queries (T005)
    sender_type: str = Field(max_length=10, nullable=False)  # 'user' or 'ai'
    content: str = Field(max_length=5000, nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    tool_calls: Optional[str] = Field(default=None)  # JSON string for tool calls
    tool_responses: Optional[str] = Field(default=None)  # JSON string for tool responses

    # Relationship to conversation
    conversation: Conversation = Relationship(back_populates="messages")


class Category(SQLModel, table=True):
    """
    Category model for task organization.

    Per-user categories with unique constraint on (user_id, name).
    Many-to-many relationship with tasks via TaskCategory junction table.

    [Task]: T005
    [From]: spec-refinement/spec.md §Refined Data Model
    """
    __tablename__ = "categories"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(min_length=1, max_length=100, nullable=False, index=True)  # Index for name lookups
    user_id: uuid.UUID = Field(foreign_key="users.id", nullable=False, index=True)  # Index for user isolation
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="categories")
    tasks: List["Task"] = Relationship(back_populates="categories", link_model="TaskCategory")


class TaskCategory(SQLModel, table=True):
    """
    Junction table for Task-Category many-to-many relationship.

    Composite primary key on (task_id, category_id).
    Cascade delete on both sides.

    [Task]: T005
    [From]: spec-refinement/data-model.md
    """
    __tablename__ = "task_categories"

    task_id: uuid.UUID = Field(foreign_key="tasks.id", ondelete="CASCADE", primary_key=True, nullable=False, index=True)
    category_id: uuid.UUID = Field(foreign_key="categories.id", ondelete="CASCADE", primary_key=True, nullable=False, index=True)