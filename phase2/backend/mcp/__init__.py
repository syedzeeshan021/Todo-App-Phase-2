"""
MCP (Model Context Protocol) Tools Registry

This module registers all MCP tools that can be called by the AI assistant.
Each tool validates JWT tokens and enforces user isolation.

[Tasks]: T006, T007
[From]: specs/003-ai-chatbot-mcp/tasks.md
[Plan]: specs/003-ai-chatbot-mcp/plan.md
"""

from typing import Dict, Callable, Any, List
from dataclasses import dataclass


@dataclass
class MCPTool:
    """Represents an MCP tool with metadata and function."""
    name: str
    description: str
    function: Callable
    parameters: Dict[str, Any]
    requires_auth: bool = True


# Registry of all MCP tools
MCP_TOOLS: Dict[str, MCPTool] = {}


def register_mcp_tool(name: str, description: str, parameters: Dict[str, Any]):
    """
    Decorator to register an MCP tool.
    
    Usage:
        @register_mcp_tool(
            name="create_task",
            description="Create a new task for the authenticated user",
            parameters={
                "title": {"type": "string", "required": True},
                "description": {"type": "string", "required": False}
            }
        )
        def create_task_impl(user_id: str, title: str, description: str = None):
            # Implementation here
            pass
    """
    def decorator(func: Callable) -> Callable:
        tool = MCPTool(
            name=name,
            description=description,
            function=func,
            parameters=parameters,
            requires_auth=True
        )
        MCP_TOOLS[name] = tool
        return func
    return decorator


def get_tool(name: str) -> MCPTool | None:
    """Get an MCP tool by name."""
    return MCP_TOOLS.get(name)


def list_tools() -> List[Dict[str, Any]]:
    """List all available MCP tools with their metadata."""
    return [
        {
            "name": tool.name,
            "description": tool.description,
            "parameters": tool.parameters
        }
        for tool in MCP_TOOLS.values()
    ]


# Import all tool implementations to register them
# This will be populated as we create tool files
# from mcp import tasks_mcp  # Task CRUD tools
# from mcp import conversations_mcp  # Conversation tools
