"""
MCP Tool: Delete Task
Implements the delete_task functionality for the AI agent to remove tasks
"""
from typing import Dict, Any
from sqlmodel import Session, select, delete
from models import Task, User
from .base_tool import BaseMCPTaskTool
from fastapi import Depends
from db import get_session
from middleware.auth_middleware import get_current_user
from datetime import datetime
import uuid


class DeleteTaskTool(BaseMCPTaskTool):
    """
    Tool for deleting tasks for the current user
    """
    
    def __init__(self, session: Session, current_user: User):
        super().__init__(session, current_user)
    
    async def run(self, task_id: str) -> Dict[str, Any]:
        """
        Execute the delete_task operation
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
            
            # Get the task from the database to verify it exists and belongs to the user
            task = self.session.exec(
                select(Task).where(Task.id == task_uuid, Task.user_id == self.current_user.id)
            ).first()
            
            if not task:
                return {
                    "success": False,
                    "message": "Task not found or you don't have permission to delete it"
                }
            
            # Delete the task from the database
            statement = delete(Task).where(Task.id == task_uuid, Task.user_id == self.current_user.id)
            result = self.session.exec(statement)
            
            if result.rowcount == 0:
                return {
                    "success": False,
                    "message": "Task not found or you don't have permission to delete it"
                }
            
            self.session.commit()
            
            # Return success response
            return {
                "success": True,
                "message": f"Task '{task.title}' has been deleted successfully"
            }
            
        except Exception as e:
            # Handle any errors during task deletion
            self.session.rollback()
            return {
                "success": False,
                "message": f"Error deleting task: {str(e)}"
            }


async def delete_task(
    task_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Delete task tool endpoint for the AI agent
    """
    tool = DeleteTaskTool(session, current_user)
    return await tool.run(task_id=task_id)