"""
Category routes for task organization.

Endpoints for CRUD operations on categories and task-category associations.
All endpoints enforce multi-user isolation (US7) - resources must belong to the authenticated user.

[Tasks]: T049, T050, T052, T053, T054, T055, T056, T057, T058
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select, func
from typing import List

from db import get_session
from models import Category, TaskCategory, Task, User
from schemas import CategoryCreate, CategoryUpdate, CategoryRead, TaskRead, CategoryBrief
from middleware.auth_middleware import get_current_user

import uuid

router = APIRouter()


class CategoryAssignRequest(BaseModel):
    """Request body for assigning a category to a task."""
    category_id: uuid.UUID


def _category_to_read(category: Category, task_count: int = 0) -> CategoryRead:
    """Convert a Category model to CategoryRead schema with task_count."""
    return CategoryRead(
        id=category.id,
        name=category.name,
        user_id=category.user_id,
        created_at=category.created_at,
        task_count=task_count
    )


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


# ---------------------------------------------------------------------------
# POST /categories - Create category for authenticated user
# [Tasks]: T049, T052
# ---------------------------------------------------------------------------
@router.post("/categories", response_model=CategoryRead, status_code=201)
def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new category for the authenticated user.

    Validates name length (1-100 chars).
    Returns 409 if a category with the same name already exists for this user.

    [Tasks]: T049, T052
    """
    # Validate name length
    if not category_data.name or len(category_data.name.strip()) == 0:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")

    if len(category_data.name) > 100:
        raise HTTPException(status_code=400, detail="Category name must be 100 characters or fewer")

    # Check for duplicate category name per user
    existing = session.exec(
        select(Category).where(
            Category.user_id == current_user.id,
            Category.name == category_data.name.strip()
        )
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="A category with this name already exists")

    # Create category
    category = Category(
        name=category_data.name.strip(),
        user_id=current_user.id
    )
    session.add(category)
    session.commit()
    session.refresh(category)

    return _category_to_read(category, task_count=0)


# ---------------------------------------------------------------------------
# GET /categories - List all user categories with task_count
# [Task]: T053
# ---------------------------------------------------------------------------
@router.get("/categories", response_model=List[CategoryRead])
def list_categories(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    List all categories for the authenticated user.

    Each category includes a task_count (number of tasks in that category).

    [Task]: T053
    """
    # Get all categories for the user
    categories = session.exec(
        select(Category).where(Category.user_id == current_user.id)
    ).all()

    result = []
    for category in categories:
        # Count tasks in this category using the TaskCategory junction table
        task_count = session.exec(
            select(func.count(TaskCategory.task_id)).where(
                TaskCategory.category_id == category.id
            )
        ).one()
        result.append(_category_to_read(category, task_count=task_count))

    return result


# ---------------------------------------------------------------------------
# GET /categories/{category_id} - Get single category
# [Task]: T054
# ---------------------------------------------------------------------------
@router.get("/categories/{category_id}", response_model=CategoryRead)
def get_category(
    category_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get a single category by ID.

    Verifies ownership - returns 404 if not found or not owned by user.

    [Task]: T054
    """
    category = session.exec(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Count tasks in this category
    task_count = session.exec(
        select(func.count(TaskCategory.task_id)).where(
            TaskCategory.category_id == category.id
        )
    ).one()

    return _category_to_read(category, task_count=task_count)


# ---------------------------------------------------------------------------
# PUT /categories/{category_id} - Update category name
# [Task]: T055
# ---------------------------------------------------------------------------
@router.put("/categories/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: uuid.UUID,
    category_data: CategoryUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update a category's name.

    Verifies ownership and checks for duplicate names.

    [Task]: T055
    """
    # Find category and verify ownership
    category = session.exec(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Validate new name
    if not category_data.name or len(category_data.name.strip()) == 0:
        raise HTTPException(status_code=400, detail="Category name cannot be empty")

    if len(category_data.name) > 100:
        raise HTTPException(status_code=400, detail="Category name must be 100 characters or fewer")

    # Check for duplicate name (excluding current category)
    existing = session.exec(
        select(Category).where(
            Category.user_id == current_user.id,
            Category.name == category_data.name.strip(),
            Category.id != category_id
        )
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="A category with this name already exists")

    # Update category name
    category.name = category_data.name.strip()
    session.add(category)
    session.commit()
    session.refresh(category)

    # Count tasks in this category
    task_count = session.exec(
        select(func.count(TaskCategory.task_id)).where(
            TaskCategory.category_id == category.id
        )
    ).one()

    return _category_to_read(category, task_count=task_count)


# ---------------------------------------------------------------------------
# DELETE /categories/{category_id} - Delete category
# [Task]: T056
# ---------------------------------------------------------------------------
@router.delete("/categories/{category_id}")
def delete_category(
    category_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete a category.

    Verifies ownership. Cascade removes TaskCategory associations (tasks persist).

    [Task]: T056
    """
    # Find category and verify ownership
    category = session.exec(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Delete category - TaskCategory associations cascade delete via DB foreign key
    session.delete(category)
    session.commit()

    return {"message": "Category deleted successfully"}


# ---------------------------------------------------------------------------
# POST /tasks/{task_id}/categories - Assign category to task
# [Task]: T057
# ---------------------------------------------------------------------------
@router.post("/tasks/{task_id}/categories", response_model=TaskRead)
def assign_category_to_task(
    task_id: uuid.UUID,
    category_assign: CategoryAssignRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Assign a category to a task.

    Validates that both task and category exist and belong to the authenticated user.
    Returns 409 if the category is already assigned to this task.

    [Task]: T057
    """
    category_id = category_assign.category_id

    # Verify category exists and belongs to user
    category = session.exec(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Verify task exists and belongs to user
    task = session.exec(
        select(Task).where(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Check if category is already assigned to this task
    existing = session.exec(
        select(TaskCategory).where(
            TaskCategory.task_id == task_id,
            TaskCategory.category_id == category_id
        )
    ).first()

    if existing:
        raise HTTPException(status_code=409, detail="Category already assigned to this task")

    # Create the association
    task_category = TaskCategory(
        task_id=task_id,
        category_id=category_id
    )
    session.add(task_category)
    session.commit()

    # Load categories for the response
    task_categories = session.exec(
        select(Category).join(TaskCategory, Category.id == TaskCategory.category_id).where(
            TaskCategory.task_id == task_id
        )
    ).all()

    categories = [
        CategoryBrief(id=cat.id, name=cat.name)
        for cat in task_categories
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


# ---------------------------------------------------------------------------
# DELETE /tasks/{task_id}/categories/{category_id} - Remove category from task
# [Task]: T058
# ---------------------------------------------------------------------------
@router.delete("/tasks/{task_id}/categories/{category_id}")
def remove_category_from_task(
    task_id: uuid.UUID,
    category_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Remove a category association from a task.

    Verifies both task and category belong to the authenticated user.

    [Task]: T058
    """
    # Verify category exists and belongs to user
    category = session.exec(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    # Verify task exists and belongs to user
    task = session.exec(
        select(Task).where(
            Task.id == task_id,
            Task.user_id == current_user.id
        )
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Find and remove the association
    task_category = session.exec(
        select(TaskCategory).where(
            TaskCategory.task_id == task_id,
            TaskCategory.category_id == category_id
        )
    ).first()

    if not task_category:
        raise HTTPException(status_code=404, detail="Category is not assigned to this task")

    session.delete(task_category)
    session.commit()

    return {"message": "Category removed from task successfully"}
