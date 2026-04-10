"""
Shared Pydantic Schemas

Contains:
- Pagination response schemas (T011)
- Category schemas (T012)
- Updated Task schemas with new fields (T013)

[Task]: T011, T012, T013
[From]: spec-refinement/spec.md §Refined Data Model
[Plan]: spec-refinement/plan.md §Phase 2
"""

import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from models import Priority


class PaginationInfo(BaseModel):
    """
    Pagination metadata in response envelope.

    [Task]: T011
    """
    page: int
    limit: int
    total: int
    total_pages: int


class PaginatedResponse(BaseModel):
    """
    Generic paginated response wrapper.

    [Task]: T011
    """
    data: list
    pagination: PaginationInfo


# Category schemas (T012)
class CategoryCreate(BaseModel):
    name: str


class CategoryUpdate(BaseModel):
    name: str


class CategoryRead(BaseModel):
    id: uuid.UUID
    name: str
    user_id: uuid.UUID
    created_at: datetime
    task_count: int = 0  # Populated by query


# Task schemas with new fields (T013)
class CategoryBrief(BaseModel):
    """Minimal category info for task response."""
    id: uuid.UUID
    name: str


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[Priority] = Priority.none
    due_date: Optional[datetime] = None
    category_ids: Optional[List[uuid.UUID]] = []


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[Priority] = None
    due_date: Optional[datetime] = None
    category_ids: Optional[List[uuid.UUID]] = None
    updated_at: Optional[datetime] = None  # For optimistic locking


class TaskRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: Optional[str] = None
    completed: bool
    priority: Priority = Priority.none
    due_date: Optional[datetime] = None
    is_archived: bool = False
    categories: List[CategoryBrief] = []
    created_at: datetime
    updated_at: datetime


class TaskPaginatedResponse(BaseModel):
    """
    Paginated task list response.

    [Task]: T011
    """
    data: List[TaskRead]
    pagination: PaginationInfo


class TaskCategoryAssign(BaseModel):
    category_id: uuid.UUID
