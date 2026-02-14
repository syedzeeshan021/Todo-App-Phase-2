"""
MCP Tool: Add Task
Implements the add_task functionality for the AI agent to create new tasks
"""
from typing import Dict, Any
from sqlmodel import Session, select
from models import Task, User
from .base_tool import BaseMCPTaskTool, authenticated_tool
from fastapi import Depends
from db import get_session
from middleware.auth_middleware import get_current_user
import uuid


class AddTaskTool(BaseMCPTaskTool):
    """
    Tool for adding new tasks to a user's task list
    """
    
    def __init__(self, session: Session, current_user: User):
        super().__init__(session, current_user)
    
    async def run(self, title: str, description: str = None) -> Dict[str, Any]:
        """
        Execute the add_task operation
        """
        try:
            # Validate input parameters
            if not title or len(title.strip()) == 0:
                return {
                    "success": False,
                    "message": "Title is required for creating a task"
                }
            
            if len(title.strip()) > 200:
                return {
                    "success": False,
                    "message": "Title must be 200 characters or less"
                }
            
            if description and len(description) > 1000:
                return {
                    "success": False,
                    "message": "Description must be 1000 characters or less"
                }
            
            # Create a new task associated with the current user
            task = Task(
                title=title.strip(),
                description=(description.strip() if description else None),
                user_id=self.current_user.id,
                completed=False
            )
            
            # Add the task to the database
            self.session.add(task)
            self.session.commit()
            self.session.refresh(task)
            
            # Return success response
            return {
                "success": True,
                "message": f"Task '{task.title}' has been added successfully",
                "task": {
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat()
                }
            }
            
        except Exception as e:
            # Handle any errors during task creation
            self.session.rollback()
            return {
                "success": False,
                "message": f"Error adding task: {str(e)}"
            }


async def add_task(
    title: str,
    description: str = None,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Add task tool endpoint for the AI agent
    """
    tool = AddTaskTool(session, current_user)
    return await tool.run(title=title, description=description)