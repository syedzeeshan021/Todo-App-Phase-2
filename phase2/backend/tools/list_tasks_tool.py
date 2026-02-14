"""
MCP Tool: List Tasks
Implements the list_tasks functionality for the AI agent to retrieve user tasks
"""
from typing import Dict, Any, List
from sqlmodel import Session, select
from models import Task, User
from .base_tool import BaseMCPTaskTool
from fastapi import Depends
from db import get_session
from middleware.auth_middleware import get_current_user


class ListTasksTool(BaseMCPTaskTool):
    """
    Tool for listing tasks for the current user
    """
    
    def __init__(self, session: Session, current_user: User):
        super().__init__(session, current_user)
    
    async def run(self, status: str = "all", limit: int = 50, offset: int = 0) -> Dict[str, Any]:
        """
        Execute the list_tasks operation
        """
        try:
            # Build query with user isolation
            query = select(Task).where(Task.user_id == self.current_user.id)
            
            # Apply status filter
            if status == "pending":
                query = query.where(Task.completed == False)
            elif status == "completed":
                query = query.where(Task.completed == True)
            
            # Apply pagination
            query = query.offset(offset).limit(limit).order_by(Task.created_at.desc())
            
            # Execute query
            tasks = self.session.exec(query).all()
            
            # Format response
            task_list = []
            for task in tasks:
                task_list.append({
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "completed": task.completed,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat()
                })
            
            return {
                "success": True,
                "message": f"Retrieved {len(task_list)} tasks",
                "tasks": task_list,
                "filters_applied": {
                    "status": status,
                    "limit": limit,
                    "offset": offset
                }
            }
            
        except Exception as e:
            # Handle any errors during task retrieval
            return {
                "success": False,
                "message": f"Error retrieving tasks: {str(e)}",
                "tasks": []
            }


async def list_tasks(
    status: str = "all",
    limit: int = 50,
    offset: int = 0,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    List tasks tool endpoint for the AI agent
    """
    tool = ListTasksTool(session, current_user)
    return await tool.run(status=status, limit=limit, offset=offset)