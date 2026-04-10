"""
Task Service - Task Operations with Optimistic Locking

This service handles:
- Task CRUD operations with user isolation
- Optimistic locking for concurrent updates (EC-001)
- Conflict detection with 409 response
- Task operation logging
- Pagination with new response envelope (T019-T025)
- Sorting by priority/due_date/completed/updated_at/title/created_at (T019-T025)
- Filtering by priority/category_id/search (T019-T025)
- Lazy archival: 90-day auto-archival of completed tasks (T004)
- Task count enforcement: 1000 tasks/user limit (T033-T035)
- Category association helpers (T005, T041-T043)

[Tasks]: T016, T019, T024, T019-T025, T033-T035, T041-T043, T004, T005
[From]: spec-refinement/spec.md §EC-001, §Refined Data Model
[Plan]: spec-refinement/plan.md §Phase 3
"""

from sqlmodel import Session, select, and_, or_, func
from models import Task, TaskCategory, Category, Priority
from datetime import datetime, timedelta
from typing import Optional, List, Tuple
import uuid
import logging

logger = logging.getLogger(__name__)


# Task limit per user (T033-T035)
MAX_TASKS_PER_USER = 1000

# Archival threshold: completed tasks older than 90 days are archived (T004)
ARCHIVAL_DAYS = 90


class OptimisticLockError(Exception):
    """
    Raised when an update conflicts with a newer version.

    [Task]: T019
    """
    def __init__(self, task_id: uuid.UUID, message: str = "Task was modified by another request"):
        self.task_id = task_id
        self.message = message
        super().__init__(message)


# Import HTTPException for error handling
from fastapi import HTTPException


def get_task_by_id(session: Session, task_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Task]:
    """
    Get a task by ID with user isolation.
    Excludes archived tasks unless explicitly requested.

    [Task]: T024
    """
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == user_id, Task.is_archived == False)
        )
    ).first()

    return task


def get_task_by_id_with_categories(session: Session, task_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Task]:
    """
    Get a task by ID with eager-loaded categories and user isolation.

    [Tasks]: T024, T005
    """
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == user_id, Task.is_archived == False)
        )
    ).first()

    if task:
        # Eager load categories
        session.refresh(task, ["categories"])

    return task


def _apply_archival_logic(session: Session, user_id: uuid.UUID) -> int:
    """
    Lazy archival: mark completed tasks older than 90 days as archived.
    Returns the number of tasks archived.

    [Task]: T004
    """
    cutoff_date = datetime.utcnow() - timedelta(days=ARCHIVAL_DAYS)

    tasks_to_archive = session.exec(
        select(Task).where(
            and_(
                Task.user_id == user_id,
                Task.completed == True,
                Task.is_archived == False,
                Task.updated_at < cutoff_date
            )
        )
    ).all()

    archived_count = 0
    for task in tasks_to_archive:
        task.is_archived = True
        task.updated_at = datetime.utcnow()
        archived_count += 1

    if archived_count > 0:
        session.commit()
        logger.info(f"Archived {archived_count} completed tasks for user_id={user_id}")

    return archived_count


def _get_sort_column(sort: str):
    """
    Map sort parameter to Task column.

    Supported: created_at, title, priority, due_date, completed, updated_at

    [Tasks]: T019-T025
    """
    sort_map = {
        "created_at": Task.created_at,
        "created": Task.created_at,
        "title": Task.title,
        "priority": Task.priority,
        "due_date": Task.due_date,
        "completed": Task.completed,
        "updated_at": Task.updated_at,
        "updated": Task.updated_at,
    }
    return sort_map.get(sort, Task.created_at)


def get_user_tasks(
    session: Session,
    user_id: uuid.UUID,
    status: Optional[str] = None,
    completed: Optional[bool] = None,
    sort: str = "created_at",
    order: str = "desc",
    priority: Optional[str] = None,
    category_id: Optional[uuid.UUID] = None,
    search: Optional[str] = None,
    page: int = 1,
    limit: int = 50
) -> Tuple[List[Task], int]:
    """
    Get user's tasks with filtering, sorting, and pagination.

    Returns paginated tasks with eager-loaded categories.
    Automatically applies lazy archival before fetching.
    Filters out archived tasks by default.

    [Tasks]: T019-T025, T004, T005
    """
    # Apply lazy archival first
    _apply_archival_logic(session, user_id)

    offset = (page - 1) * limit

    # Build base query with user isolation and exclude archived
    query = select(Task).where(
        and_(Task.user_id == user_id, Task.is_archived == False)
    )

    # Apply status filter (legacy: supports "pending", "completed", "all")
    if status == "pending":
        query = query.where(Task.completed == False)
    elif status == "completed":
        query = query.where(Task.completed == True)

    # Apply completed filter (new explicit boolean)
    if completed is not None:
        query = query.where(Task.completed == completed)

    # Apply priority filter (T019-T025)
    if priority is not None:
        try:
            priority_enum = Priority(priority)
            query = query.where(Task.priority == priority_enum)
        except ValueError:
            logger.warning(f"Invalid priority filter: {priority}")

    # Apply category_id filter with FK join (T019-T025, T005)
    if category_id is not None:
        query = query.join(TaskCategory, Task.id == TaskCategory.task_id).where(
            TaskCategory.category_id == category_id
        )

    # Apply search filter: ILIKE on title or description (T019-T025)
    if search is not None and search.strip():
        search_pattern = f"%{search.strip()}%"
        query = query.where(
            or_(
                Task.title.ilike(search_pattern),
                Task.description.ilike(search_pattern)
            )
        )

    # Get total count before pagination
    count_query = query.with_only_columns(func.count(Task.id))
    total_count = session.exec(count_query).one()

    # Apply sorting (T019-T025)
    sort_column = _get_sort_column(sort)
    if order.lower() == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # Apply pagination
    query = query.offset(offset).limit(limit)

    tasks = session.exec(query).all()

    # Eager load categories for each task
    for task in tasks:
        session.refresh(task, ["categories"])

    return tasks, total_count


def count_user_tasks(session: Session, user_id: uuid.UUID) -> int:
    """
    Count non-archived tasks for a user.
    Used for enforcing the 1000 task limit.

    [Tasks]: T033-T035
    """
    count = session.exec(
        select(func.count(Task.id)).where(
            and_(Task.user_id == user_id, Task.is_archived == False)
        )
    ).one()

    return count


def check_task_limit(session: Session, user_id: uuid.UUID) -> bool:
    """
    Check if user has reached the task limit (1000 tasks).
    Returns True if limit is reached (should reject), False otherwise.

    [Tasks]: T033-T035
    """
    current_count = count_user_tasks(session, user_id)
    return current_count >= MAX_TASKS_PER_USER


def create_task(
    session: Session,
    user_id: uuid.UUID,
    title: str,
    description: Optional[str] = None,
    priority: Priority = Priority.none,
    due_date: Optional[datetime] = None,
    completed: bool = False,
    category_ids: Optional[List[uuid.UUID]] = None
) -> Task:
    """
    Create a new task with user association and optional category assignments.

    [Tasks]: T024, T033-T035, T005
    """
    task = Task(
        user_id=user_id,
        title=title,
        description=description,
        completed=completed,
        priority=priority,
        due_date=due_date,
        is_archived=False
    )

    session.add(task)
    session.flush()  # Flush to get task.id before committing

    # Associate categories if provided (T005, T033-T035)
    if category_ids:
        _sync_categories(session, task.id, user_id, category_ids)

    session.commit()
    session.refresh(task)
    session.refresh(task, ["categories"])

    logger.info(f"Task created: task_id={task.id}, user_id={user_id}, title={title}, priority={priority}")

    return task


def _sync_categories(
    session: Session,
    task_id: uuid.UUID,
    user_id: uuid.UUID,
    category_ids: List[uuid.UUID]
) -> None:
    """
    Helper: Sync task-category associations.
    Removes existing associations and creates new ones for provided category_ids.
    Validates that categories belong to the user.

    [Tasks]: T005, T041-T043
    """
    # Remove existing associations
    session.exec(
        select(TaskCategory).where(TaskCategory.task_id == task_id)
    ).all()

    # Delete all existing TaskCategory entries for this task
    existing = session.exec(
        select(TaskCategory).where(TaskCategory.task_id == task_id)
    ).all()
    for tc in existing:
        session.delete(tc)

    session.flush()

    # Validate and create new associations
    for cat_id in category_ids:
        # Verify category exists and belongs to user
        category = session.exec(
            select(Category).where(
                and_(Category.id == cat_id, Category.user_id == user_id)
            )
        ).first()

        if not category:
            logger.warning(f"Category {cat_id} not found or not owned by user {user_id}")
            continue

        task_cat = TaskCategory(task_id=task_id, category_id=cat_id)
        session.add(task_cat)

    session.flush()


def _sync_categories_diff(
    session: Session,
    task_id: uuid.UUID,
    user_id: uuid.UUID,
    new_category_ids: List[uuid.UUID]
) -> None:
    """
    Helper: Sync task-category associations using diff approach.
    Only adds/removes what changed instead of full replacement.
    Validates that categories belong to the user.

    [Tasks]: T005, T041-T043
    """
    # Get current category IDs for this task
    current_links = session.exec(
        select(TaskCategory).where(TaskCategory.task_id == task_id)
    ).all()
    current_cat_ids = {link.category_id for link in current_links}

    new_cat_id_set = set(new_category_ids)

    # Categories to remove
    to_remove = current_cat_ids - new_cat_id_set
    for link in current_links:
        if link.category_id in to_remove:
            session.delete(link)

    # Categories to add
    to_add = new_cat_id_set - current_cat_ids
    for cat_id in to_add:
        # Verify category exists and belongs to user
        category = session.exec(
            select(Category).where(
                and_(Category.id == cat_id, Category.user_id == user_id)
            )
        ).first()

        if not category:
            logger.warning(f"Category {cat_id} not found or not owned by user {user_id}")
            continue

        task_cat = TaskCategory(task_id=task_id, category_id=cat_id)
        session.add(task_cat)

    session.flush()


def update_task_with_optimistic_locking(
    session: Session,
    task_id: uuid.UUID,
    user_id: uuid.UUID,
    title: Optional[str] = None,
    description: Optional[str] = None,
    priority: Optional[Priority] = None,
    due_date: Optional[datetime] = None,
    category_ids: Optional[List[uuid.UUID]] = None,
    expected_updated_at: Optional[datetime] = None
) -> Task:
    """
    Update a task with optimistic locking to prevent concurrent update conflicts.

    Optimistic locking (EC-001):
    - Check if task's updated_at matches expected timestamp
    - If mismatch, raise OptimisticLockError (409 Conflict)
    - If match, update task and bump updated_at

    [Tasks]: T016, T019, T041-T043
    """
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == user_id, Task.is_archived == False)
        )
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Check for optimistic locking conflict
    if expected_updated_at is not None:
        # Compare timestamps (with 1 second tolerance for clock skew)
        time_diff = abs((task.updated_at - expected_updated_at).total_seconds())
        if time_diff > 1:
            # Task was modified since client fetched it
            logger.warning(
                f"Optimistic lock conflict: task_id={task_id}, "
                f"expected={expected_updated_at}, actual={task.updated_at}"
            )

            raise OptimisticLockError(
                task_id=task_id,
                message="This task was modified by another request. Please refresh and try again."
            )

    # Update fields
    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if priority is not None:
        task.priority = priority
    if due_date is not None:
        task.due_date = due_date

    # Sync category associations using diff approach (T041-T043, T005)
    if category_ids is not None:
        _sync_categories_diff(session, task_id, user_id, category_ids)

    # Bump updated_at timestamp (EC-001: last-write-wins with conflict detection)
    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)
    session.refresh(task, ["categories"])

    logger.info(f"Task updated: task_id={task.id}, user_id={user_id}")

    return task


def update_task_completion(
    session: Session,
    task_id: uuid.UUID,
    user_id: uuid.UUID,
    completed: bool,
    expected_updated_at: Optional[datetime] = None
) -> Task:
    """
    Update task completion status with optimistic locking.
    Ensures updated_at is always set on completion change.

    [Tasks]: T016, T019, T046
    """
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == user_id, Task.is_archived == False)
        )
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Check for optimistic locking conflict
    if expected_updated_at is not None:
        time_diff = abs((task.updated_at - expected_updated_at).total_seconds())
        if time_diff > 1:
            raise OptimisticLockError(
                task_id=task_id,
                message="This task was modified by another request. Please refresh and try again."
            )

    # Update completion status and always set updated_at (T046)
    task.completed = completed
    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)

    logger.info(f"Task completion updated: task_id={task.id}, completed={completed}")

    return task


def soft_delete_task(session: Session, task_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    """
    Soft delete a task by setting is_archived=TRUE and removing TaskCategory associations.
    Does not hard delete the task record.

    [Task]: T048
    """
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == user_id, Task.is_archived == False)
        )
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Remove all TaskCategory associations (T048)
    category_links = session.exec(
        select(TaskCategory).where(TaskCategory.task_id == task_id)
    ).all()
    for link in category_links:
        session.delete(link)

    # Soft delete: set is_archived=TRUE
    task.is_archived = True
    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()

    logger.info(f"Task soft deleted: task_id={task_id}, user_id={user_id}")

    return True


def delete_task(session: Session, task_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    """
    Delete a task with user isolation.
    Legacy: now uses soft delete via soft_delete_task().

    [Task]: T024
    """
    return soft_delete_task(session, task_id, user_id)
