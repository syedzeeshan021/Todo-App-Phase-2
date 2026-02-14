"""
MCP Tool: Update Task
Implements the update_task functionality for the AI agent to modify existing tasks
"""
from typing import Dict, Any
from sqlmodel import Session, select
from models import Task, User
from .base_tool import BaseMCPTaskTool
from fastapi import Depends
from db import get_session
from middleware.auth_middleware import get_current_user
from datetime import datetime
import uuid


class UpdateTaskTool(BaseMCPTaskTool):
    """
    Tool for updating existing tasks for the current user
    """
    
    def __init__(self, session: Session, current_user: User):
        super().__init__(session, current_user)
    
    async def run(self, task_id: str, title: str = None, description: str = None) -> Dict[str, Any]:
        """
        Execute the update_task operation
        """
        try:
            # Validate task_id
            try:
                task_uuid = uuid.UUID(task_id)
            except ValueError:
                return {
                    "success": False,
                    "message": "Invalid task ID format"
                }
            
            # Get the task from the database
            task = self.session.exec(
                select(Task).where(Task.id == task_uuid, Task.user_id == self.current_user.id)
            ).first()
            
            if not task:
                return {
                    "success": False,
                    "message": "Task not found or you don't have permission to update it"
                }
            
            # Update task fields if provided
            if title is not None:
                if len(title.strip()) == 0:
                    return {
                        "success": False,
                        "message": "Title cannot be empty"
                    }
                if len(title.strip()) > 200:
                    return {
                        "success": False,
                        "message": "Title must be 200 characters or less"
                    }
                task.title = title.strip()
            
            if description is not None:
                if len(description) > 1000:
                    return {
                        "success": False,
                        "message": "Description must be 1000 characters or less"
                    }
                task.description = description
            
            # Update the timestamp
            task.updated_at = datetime.utcnow()
            
            # Commit changes to the database
            self.session.add(task)
            self.session.commit()
            self.session.refresh(task)
            
            # Return success response
            return {
                "success": True,
                "message": f"Task '{task.title}' has been updated successfully",
                "task": {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat()
                }
            }
            
        except Exception as e:
            # Handle any errors during task update
            self.session.rollback()
            return {
                "success": False,
                "message": f"Error updating task: {str(e)}"
            }


async def update_task(
    task_id: str,
    title: str = None,
    description: str = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Update task tool endpoint for the AI agent
    """
    tool = UpdateTaskTool(session, current_user)
    return await tool.run(task_id=task_id, title=title, description=description)