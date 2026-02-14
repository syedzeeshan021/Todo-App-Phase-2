"""
Base tool class for MCP tools that interact with the task management system
Ensures proper authentication and user isolation
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
from fastapi import Depends
from models import User
from sqlmodel import Session


class BaseMCPTaskTool(ABC):
    """
    Base class for all MCP tools that interact with the task management system
    Ensures proper authentication and user isolation for all operations
    """
    
    def __init__(self, session: Session, current_user: User):
        self.session = session
        self.current_user = current_user
        self.user_id = current_user.id
    
    @abstractmethod
    async def run(self, **kwargs) -> Dict[str, Any]:
        """
        Execute the tool with the given parameters
        Must be implemented by subclasses
        """
        pass
    
    def validate_user_access(self, target_user_id: str) -> bool:
        """
        Validate that the current user has access to the target user's resources
        For this application, users can only access their own resources
        """
        return str(self.user_id) == str(target_user_id)


# Decorator to ensure proper authentication for MCP tools
def authenticated_tool(func):
    """
    Decorator to ensure MCP tools are called with proper authentication
    """
    async def wrapper(*args, **kwargs):
        # This decorator would ensure the tool is called with proper authentication
        # In our case, authentication is handled at the route level
        return await func(*args, **kwargs)
    return wrapper