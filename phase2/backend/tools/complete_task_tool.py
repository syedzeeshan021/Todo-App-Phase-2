"""
MCP Tool: Complete Task
Implements the complete_task functionality for the AI agent to mark tasks as complete/incomplete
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


class CompleteTaskTool(BaseMCPTaskTool):
    """
    Tool for marking tasks as complete or incomplete
    """
    
    def __init__(self, session: Session, current_user: User):
        super().__init__(session, current_user)
    
    async def run(self, task_id: str, completed: bool) -> Dict[str, Any]:
        """
        Execute the complete_task operation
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
                    "message": "Task not found or you don't have permission to modify it"
                }
            
            # Update the completion status
            task.completed = completed
            task.updated_at = datetime.utcnow()
            
            # Commit changes to the database
            self.session.add(task)
            self.session.commit()
            self.session.refresh(task)
            
            # Return success response
            status_text = "completed" if completed else "marked as pending"
            return {
                "success": True,
                "message": f"Task '{task.title}' has been {status_text}",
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
            # Handle any errors during task completion update
            self.session.rollback()
            return {
                "success": False,
                "message": f"Error updating task completion: {str(e)}"
            }


async def complete_task(
    task_id: str,
    completed: bool,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Complete task tool endpoint for the AI agent
    """
    tool = CompleteTaskTool(session, current_user)
    return await tool.run(task_id=task_id, completed=completed)