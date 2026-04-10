from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel
from sqlmodel import Session
from db import get_session
from models import Task, User, Priority
from middleware.auth_middleware import get_current_user
from typing import List, Optional
import uuid
from datetime import datetime
import logging
import math

# Import task service with optimistic locking and extended features (Tasks T016, T019, T019-T025, T033-T035, T041-T043, T046, T048)
from services.task_service import (
    get_task_by_id,
    get_task_by_id_with_categories,
    get_user_tasks,
    create_task,
    update_task_with_optimistic_locking,
    update_task_completion,
    soft_delete_task,
    delete_task,
    check_task_limit,
    OptimisticLockError
)

# Import schemas (T011, T013)
from schemas import (
    TaskCreate,
    TaskUpdate,
    TaskRead,
    TaskPaginatedResponse,
    PaginationInfo,
    CategoryBrief
)

# Configure logging (T024)
logger = logging.getLogger(__name__)

router = APIRouter()


class TaskCompletion(BaseModel):
    """Schema for task completion update."""
    completed: bool
    updated_at: Optional[datetime] = None  # For optimistic locking (EC-001)


def _task_to_read(task: Task) -> TaskRead:
    """Convert a Task model to TaskRead schema with eager-loaded categories."""
    categories = []
    if hasattr(task, 'categories') and task.categories:
        categories = [
            CategoryBrief(id=cat.id, name=cat.name)
            for cat in task.categories
        ]

    return TaskRead(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        priority=task.priority,
        due_date=task.due_date,
        is_archived=task.is_archived,
        categories=categories,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


@router.get("/{user_id}/tasks", response_model=TaskPaginatedResponse)
def get_tasks(
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    # Legacy status filter (kept for backward compatibility)
    status: Optional[str] = Query(None, description="Filter by status: pending, completed, all"),
    # New filters (T019-T025)
    completed: Optional[bool] = Query(None, description="Filter by completed status"),
    priority: Optional[str] = Query(None, description="Filter by priority: none, low, medium, high"),
    category_id: Optional[uuid.UUID] = Query(None, description="Filter by category ID"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    # Sorting (T019-T025)
    sort: str = Query("created_at", description="Sort by: created_at, title, priority, due_date, completed, updated_at"),
    order: str = Query("desc", description="Sort order: asc, desc"),
    # Pagination (T019-T025)
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(50, ge=1, le=100, description="Items per page")
):
    """
    Get paginated, filtered, and sorted list of user's tasks.

    Accepts: page, limit, sort, order, completed, priority, category_id, search
    Returns: TaskPaginatedResponse with data + pagination envelope

    [Tasks]: T019-T025
    """
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to access these tasks")

    # Get tasks with filtering, sorting, and pagination
    tasks, total_count = get_user_tasks(
        session=session,
        user_id=current_user.id,
        status=status,
        completed=completed,
        sort=sort,
        order=order,
        priority=priority,
        category_id=category_id,
        search=search,
        page=page,
        limit=limit
    )

    # Calculate pagination metadata
    total_pages = math.ceil(total_count / limit) if limit > 0 else 0

    # Convert to response model
    task_list = [_task_to_read(task) for task in tasks]

    return TaskPaginatedResponse(
        data=task_list,
        pagination=PaginationInfo(
            page=page,
            limit=limit,
            total=total_count,
            total_pages=total_pages
        )
    )


@router.post("/{user_id}/tasks", response_model=TaskRead)
def create_task_route(
    user_id: uuid.UUID,
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new task with priority, due_date, and optional category assignments.
    Enforces 1000 task limit per user (returns 403 if exceeded).
    Creates TaskCategory associations for provided category_ids.

    [Tasks]: T033-T035, T005
    """
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to create tasks for this user")

    # Validate title length
    if len(task_data.title) < 1 or len(task_data.title) > 200:
        raise HTTPException(status_code=400, detail="Title must be between 1 and 200 characters")

    # Validate description length if provided
    if task_data.description and len(task_data.description) > 1000:
        raise HTTPException(status_code=400, detail="Description must be less than 1000 characters")

    # Enforce task limit (T033-T035)
    if check_task_limit(session, current_user.id):
        raise HTTPException(
            status_code=403,
            detail="Task limit reached. Maximum 1000 tasks per user. Please archive or delete some tasks before creating new ones."
        )

    # Create new task with new fields (T033-T035, T005)
    task = create_task(
        session=session,
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority if task_data.priority else Priority.none,
        due_date=task_data.due_date,
        category_ids=task_data.category_ids if task_data.category_ids else []
    )

    return _task_to_read(task)


@router.get("/{user_id}/tasks/{task_id}", response_model=TaskRead)
def get_task(
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get a specific task by ID with eager-loaded categories.

    [Task]: T024
    """
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to access this task")

    # Get the specific task with categories
    task = get_task_by_id_with_categories(session, task_id, current_user.id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return _task_to_read(task)


@router.put("/{user_id}/tasks/{task_id}", response_model=TaskRead)
def update_task(
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    task_data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update a task with optimistic locking (EC-001).
    Supports updating priority, due_date, and category_ids.
    Handles category_ids diff/sync (only adds/removes changed associations).

    Returns 409 Conflict if task was modified by another request.
    Error message: "This task was modified by another request. Please refresh and try again."

    [Tasks]: T017, T018, T021, T041-T043
    """
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to update this task")

    try:
        # Use service layer with optimistic locking and category sync (T041-T043)
        updated_task = update_task_with_optimistic_locking(
            session=session,
            task_id=task_id,
            user_id=current_user.id,
            title=task_data.title,
            description=task_data.description,
            priority=task_data.priority,
            due_date=task_data.due_date,
            category_ids=task_data.category_ids,
            expected_updated_at=task_data.updated_at  # For optimistic locking check
        )

        return _task_to_read(updated_task)

    except OptimisticLockError as e:
        # Return 409 Conflict for stale updates (EC-001)
        logger.warning(f"Optimistic lock conflict: task_id={task_id}, user_id={current_user.id}")
        raise HTTPException(
            status_code=409,  # Conflict
            detail=e.message
        )


@router.patch("/{user_id}/tasks/{task_id}/complete", response_model=TaskRead)
def update_task_completion_route(
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    completion_data: TaskCompletion,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update task completion status with optimistic locking (EC-001).
    Ensures updated_at is always set when completion changes.

    Returns 409 Conflict if task was modified by another request.

    [Tasks]: T017, T018, T021, T046
    """
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to update this task")

    try:
        updated_task = update_task_completion(
            session=session,
            task_id=task_id,
            user_id=current_user.id,
            completed=completion_data.completed,
            expected_updated_at=completion_data.updated_at
        )

        return _task_to_read(updated_task)

    except OptimisticLockError as e:
        logger.warning(f"Optimistic lock conflict: task_id={task_id}, user_id={current_user.id}")
        raise HTTPException(
            status_code=409,
            detail=e.message
        )


@router.delete("/{user_id}/tasks/{task_id}")
def delete_task_route(
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Soft delete a task: sets is_archived=TRUE and removes TaskCategory associations.
    Does not hard delete the task record.

    [Task]: T048
    """
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to delete this task")

    # Soft delete: set is_archived=TRUE, remove TaskCategory associations (T048)
    soft_delete_task(session, task_id, current_user.id)

    return {"message": "Task archived successfully"}
