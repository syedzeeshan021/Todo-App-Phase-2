"""
Task MCP Tools

MCP tools for task CRUD operations with JWT validation and user isolation.
These tools are called by the AI assistant to manage tasks on behalf of users.

[Tasks]: T009-T014
[From]: specs/003-ai-chatbot-mcp/tasks.md
[Plan]: specs/003-ai-chatbot-mcp/plan.md
"""

from sqlmodel import Session, select
from datetime import datetime
from typing import List, Optional, Dict, Any
import uuid

from mcp import register_mcp_tool
from mcp.auth_mcp import extract_user_id, MCPAuthError
from db import get_session
from models import Task
from services.task_service import (
    get_task_by_id,
    get_user_tasks,
    create_task as create_task_service,
    update_task_with_optimistic_locking,
    update_task_completion,
    delete_task,
    OptimisticLockError
)


# T009: Create Task MCP Tool
@register_mcp_tool(
    name="create_task",
    description="Create a new task for the authenticated user. Use this when the user wants to add a new todo item.",
    parameters={
        "title": {"type": "string", "required": True, "description": "Task title (1-200 characters)"},
        "description": {"type": "string", "required": False, "description": "Optional task description (max 1000 characters)"}
    }
)
def create_task_mcp(authorization: str, title: str, description: Optional[str] = None) -> Dict[str, Any]:
    """
    Create a new task via MCP.
    
    [Task]: T009
    """
    try:
        # Extract and validate user from JWT token
        user_id = extract_user_id(authorization)
        
        # Validate title length
        if len(title) < 1 or len(title) > 200:
            return {"success": False, "error": "Title must be between 1 and 200 characters"}
        
        # Validate description length if provided
        if description and len(description) > 1000:
            return {"success": False, "error": "Description must be less than 1000 characters"}
        
        # Create task using service layer
        with Session(get_session().engine) as session:
            task = create_task_service(
                session=session,
                user_id=uuid.UUID(user_id),
                title=title,
                description=description
            )
        
        return {
            "success": True,
            "task": {
                "id": str(task.id),
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat()
            },
            "message": f"Task '{title}' created successfully"
        }
        
    except MCPAuthError as e:
        return {"success": False, "error": f"Authentication failed: {e.message}"}
    except Exception as e:
        return {"success": False, "error": f"Failed to create task: {str(e)}"}


# T010: Get Tasks MCP Tool
@register_mcp_tool(
    name="get_tasks",
    description="Retrieve all tasks for the authenticated user. Optionally filter by status (all/pending/completed) or sort by created/title.",
    parameters={
        "status": {"type": "string", "required": False, "description": "Filter by status: 'all', 'pending', or 'completed'"},
        "sort": {"type": "string", "required": False, "description": "Sort by: 'created' or 'title'"},
        "limit": {"type": "integer", "required": False, "description": "Number of tasks to return (default: 50)"},
        "offset": {"type": "integer", "required": False, "description": "Offset for pagination (default: 0)"}
    }
)
def get_tasks_mcp(authorization: str, status_filter: Optional[str] = "all", sort: Optional[str] = "created", limit: int = 50, offset: int = 0) -> Dict[str, Any]:
    """
    Get user's tasks via MCP.
    
    [Task]: T010
    """
    try:
        # Extract and validate user from JWT token
        user_id = extract_user_id(authorization)
        
        with Session(get_session().engine) as session:
            tasks, total_count = get_user_tasks(
                session=session,
                user_id=uuid.UUID(user_id),
                status=status_filter,
                sort=sort,
                limit=limit,
                offset=offset
            )
        
        task_list = [
            {
                "id": str(task.id),
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
            }
            for task in tasks
        ]
        
        return {
            "success": True,
            "tasks": task_list,
            "total_count": total_count,
            "limit": limit,
            "offset": offset,
            "message": f"Retrieved {len(task_list)} tasks"
        }
        
    except MCPAuthError as e:
        return {"success": False, "error": f"Authentication failed: {e.message}"}
    except Exception as e:
        return {"success": False, "error": f"Failed to get tasks: {str(e)}"}


# T011: Get Task MCP Tool
@register_mcp_tool(
    name="get_task",
    description="Retrieve a specific task by ID for the authenticated user.",
    parameters={
        "task_id": {"type": "string", "required": True, "description": "The UUID of the task to retrieve"}
    }
)
def get_task_mcp(authorization: str, task_id: str) -> Dict[str, Any]:
    """
    Get a specific task via MCP.
    
    [Task]: T011
    """
    try:
        # Extract and validate user from JWT token
        user_id = extract_user_id(authorization)
        
        with Session(get_session().engine) as session:
            task = get_task_by_id(
                session=session,
                task_id=uuid.UUID(task_id),
                user_id=uuid.UUID(user_id)
            )
        
        if not task:
            return {"success": False, "error": "Task not found"}
        
        return {
            "success": True,
            "task": {
                "id": str(task.id),
                "title": task.title,
                "description": task.description,
                "completed": task.completed,
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
            },
            "message": "Task retrieved successfully"
        }
        
    except MCPAuthError as e:
        return {"success": False, "error": f"Authentication failed: {e.message}"}
    except Exception as e:
        return {"success": False, "error": f"Failed to get task: {str(e)}"}


# T012: Update Task MCP Tool
@register_mcp_tool(
    name="update_task",
    description="Update an existing task's title or description for the authenticated user.",
    parameters={
        "task_id": {"type": "string", "required": True, "description": "The UUID of the task to update"},
        "title": {"type": "string", "required": False, "description": "New task title (1-200 characters)"},
        "description": {"type": "string", "required": False, "description": "New task description (max 1000 characters)"},
        "updated_at": {"type": "string", "required": False, "description": "The known updated_at timestamp for optimistic locking"}
    }
)
def update_task_mcp(authorization: str, task_id: str, title: Optional[str] = None, description: Optional[str] = None, updated_at: Optional[str] = None) -> Dict[str, Any]:
    """
    Update a task via MCP with optimistic locking.
    
    [Task]: T012
    """
    try:
        # Extract and validate user from JWT token
        user_id = extract_user_id(authorization)
        
        expected_updated_at = None
        if updated_at:
            expected_updated_at = datetime.fromisoformat(updated_at.replace('Z', '+00:00'))
        
        with Session(get_session().engine) as session:
            updated_task = update_task_with_optimistic_locking(
                session=session,
                task_id=uuid.UUID(task_id),
                user_id=uuid.UUID(user_id),
                title=title,
                description=description,
                expected_updated_at=expected_updated_at
            )
        
        return {
            "success": True,
            "task": {
                "id": str(updated_task.id),
                "title": updated_task.title,
                "description": updated_task.description,
                "completed": updated_task.completed,
                "updated_at": updated_task.updated_at.isoformat()
            },
            "message": "Task updated successfully"
        }
        
    except OptimisticLockError as e:
        return {
            "success": False,
            "error": "conflict",
            "message": e.message,
            "conflict_type": "optimistic_lock"
        }
    except MCPAuthError as e:
        return {"success": False, "error": f"Authentication failed: {e.message}"}
    except Exception as e:
        return {"success": False, "error": f"Failed to update task: {str(e)}"}


# T013: Delete Task MCP Tool
@register_mcp_tool(
    name="delete_task",
    description="Delete a specific task for the authenticated user.",
    parameters={
        "task_id": {"type": "string", "required": True, "description": "The UUID of the task to delete"}
    }
)
def delete_task_mcp(authorization: str, task_id: str) -> Dict[str, Any]:
    """
    Delete a task via MCP.
    
    [Task]: T013
    """
    try:
        # Extract and validate user from JWT token
        user_id = extract_user_id(authorization)
        
        with Session(get_session().engine) as session:
            delete_task(
                session=session,
                task_id=uuid.UUID(task_id),
                user_id=uuid.UUID(user_id)
            )
        
        return {
            "success": True,
            "message": "Task deleted successfully"
        }
        
    except MCPAuthError as e:
        return {"success": False, "error": f"Authentication failed: {e.message}"}
    except Exception as e:
        return {"success": False, "error": f"Failed to delete task: {str(e)}"}


# T014: Complete Task MCP Tool
@register_mcp_tool(
    name="complete_task",
    description="Mark a task as complete or incomplete for the authenticated user.",
    parameters={
        "task_id": {"type": "string", "required": True, "description": "The UUID of the task to update"},
        "completed": {"type": "boolean", "required": True, "description": "Whether the task is completed (true) or not (false)"},
        "updated_at": {"type": "string", "required": False, "description": "The known updated_at timestamp for optimistic locking"}
    }
)
def complete_task_mcp(authorization: str, task_id: str, completed: bool, updated_at: Optional[str] = None) -> Dict[str, Any]:
    """
    Mark a task as complete/incomplete via MCP with optimistic locking.
    
    [Task]: T014
    """
    try:
        # Extract and validate user from JWT token
        user_id = extract_user_id(authorization)
        
        expected_updated_at = None
        if updated_at:
            expected_updated_at = datetime.fromisoformat(updated_at.replace('Z', '+00:00'))
        
        with Session(get_session().engine) as session:
            updated_task = update_task_completion(
                session=session,
                task_id=uuid.UUID(task_id),
                user_id=uuid.UUID(user_id),
                completed=completed,
                expected_updated_at=expected_updated_at
            )
        
        return {
            "success": True,
            "task": {
                "id": str(updated_task.id),
                "title": updated_task.title,
                "description": updated_task.description,
                "completed": updated_task.completed,
                "updated_at": updated_task.updated_at.isoformat()
            },
            "message": f"Task marked as {'complete' if completed else 'incomplete'}"
        }
        
    except OptimisticLockError as e:
        return {
            "success": False,
            "error": "conflict",
            "message": e.message,
            "conflict_type": "optimistic_lock"
        }
    except MCPAuthError as e:
        return {"success": False, "error": f"Authentication failed: {e.message}"}
    except Exception as e:
        return {"success": False, "error": f"Failed to update task: {str(e)}"}
