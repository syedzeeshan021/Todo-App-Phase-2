from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, and_
from db import get_session
from models import Task, User
from middleware.auth_middleware import get_current_user
from typing import List, Optional
import uuid

router = APIRouter()

from pydantic import BaseModel
from datetime import datetime

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None

class TaskRead(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    title: str
    description: Optional[str] = None
    completed: bool
    created_at: datetime
    updated_at: datetime

class TaskCompletion(BaseModel):
    completed: bool

class TaskListResponse(BaseModel):
    tasks: List[TaskRead]
    total_count: int
    limit: int
    offset: int

@router.get("/{user_id}/tasks", response_model=TaskListResponse)
def get_tasks(
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    status: str = Query("all", description="Filter by status: all, pending, completed"),
    sort: str = Query("created", description="Sort by: created, title"),
    limit: int = Query(50, ge=1, le=100, description="Number of tasks to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to access these tasks")
    
    # Build query with user isolation
    query = select(Task).where(Task.user_id == current_user.id)
    
    # Apply status filter
    if status == "pending":
        query = query.where(Task.completed == False)
    elif status == "completed":
        query = query.where(Task.completed == True)
    
    # Apply sorting
    if sort == "title":
        query = query.order_by(Task.title)
    else:  # default to created date
        query = query.order_by(Task.created_at.desc())
    
    # Apply pagination
    query = query.offset(offset).limit(limit)
    
    tasks = session.exec(query).all()
    
    # Get total count for pagination info
    count_query = select(Task).where(Task.user_id == current_user.id)
    if status == "pending":
        count_query = count_query.where(Task.completed == False)
    elif status == "completed":
        count_query = count_query.where(Task.completed == True)
    
    total_count = session.exec(count_query).count()
    
    # Convert to response model
    task_list = []
    for task in tasks:
        task_list.append(TaskRead(
            id=task.id,
            user_id=task.user_id,
            title=task.title,
            description=task.description,
            completed=task.completed,
            created_at=task.created_at,
            updated_at=task.updated_at
        ))
    
    return TaskListResponse(
        tasks=task_list,
        total_count=total_count,
        limit=limit,
        offset=offset
    )

@router.post("/{user_id}/tasks", response_model=TaskRead)
def create_task(
    user_id: uuid.UUID,
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)):
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to create tasks for this user")
    
    # Validate title length
    if len(task_data.title) < 1 or len(task_data.title) > 200:
        raise HTTPException(status_code=400, detail="Title must be between 1 and 200 characters")
    
    # Validate description length if provided
    if task_data.description and len(task_data.description) > 1000:
        raise HTTPException(status_code=400, detail="Description must be less than 1000 characters")
    
    # Create new task
    task = Task(
        title=task_data.title,
        description=task_data.description,
        user_id=current_user.id,
        completed=False
    )
    
    session.add(task)
    session.commit()
    session.refresh(task)
    
    return TaskRead(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        created_at=task.created_at,
        updated_at=task.updated_at
    )

@router.get("/{user_id}/tasks/{task_id}", response_model=TaskRead)
def get_task(
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)):
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to access this task")
    
    # Get the specific task
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == current_user.id)
        )
    ).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return TaskRead(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        created_at=task.created_at,
        updated_at=task.updated_at
    )

@router.put("/{user_id}/tasks/{task_id}", response_model=TaskRead)
def update_task(
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    task_data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)):
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to update this task")
    
    # Get the specific task
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == current_user.id)
        )
    ).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Update task fields if provided
    if task_data.title is not None:
        if len(task_data.title) < 1 or len(task_data.title) > 200:
            raise HTTPException(status_code=400, detail="Title must be between 1 and 200 characters")
        task.title = task_data.title
    
    if task_data.description is not None:
        if len(task_data.description) > 1000:
            raise HTTPException(status_code=400, detail="Description must be less than 1000 characters")
        task.description = task_data.description
    
    # Update the updated_at timestamp
    task.updated_at = datetime.utcnow()
    
    session.add(task)
    session.commit()
    session.refresh(task)
    
    return TaskRead(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        created_at=task.created_at,
        updated_at=task.updated_at
    )

@router.patch("/{user_id}/tasks/{task_id}/complete", response_model=TaskRead)
def update_task_completion(
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    completion_data: TaskCompletion,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)):
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to update this task")
    
    # Get the specific task
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == current_user.id)
        )
    ).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Update completion status
    task.completed = completion_data.completed
    task.updated_at = datetime.utcnow()
    
    session.add(task)
    session.commit()
    session.refresh(task)
    
    return TaskRead(
        id=task.id,
        user_id=task.user_id,
        title=task.title,
        description=task.description,
        completed=task.completed,
        created_at=task.created_at,
        updated_at=task.updated_at
    )

@router.delete("/{user_id}/tasks/{task_id}")
def delete_task(
    user_id: uuid.UUID,
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)):
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to delete this task")
    
    # Get the specific task
    task = session.exec(
        select(Task).where(
            and_(Task.id == task_id, Task.user_id == current_user.id)
        )
    ).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Delete the task
    session.delete(task)
    session.commit()
    
    return {"message": "Task deleted successfully"}