"""
OpenAI Service (Gemini Integration)

Integrates Google Gemini API for intent recognition and AI responses.
Connects MCP tools to AI for automated task management.

[Tasks]: T048, T049, T050
[From]: specs/003-ai-chatbot-mcp/tasks.md
[Plan]: specs/003-ai-chatbot-mcp/plan.md
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import logging

from services.ai.gemini_client import gemini_client
from mcp import list_tools, get_tool
from mcp.auth_mcp import MCPAuthError

logger = logging.getLogger(__name__)


class ChatService:
    """
    Chat service that integrates Gemini AI with MCP tools.
    Handles intent recognition, tool routing, and response generation.
    """

    def __init__(self):
        self.gemini = gemini_client

    def process_chat_message(
        self,
        user_message: str,
        user_id: str,
        conversation_history: List[Dict[str, Any]] = None,
        authorization: str = None
    ) -> Dict[str, Any]:
        """
        Process a chat message using Gemini AI and execute MCP tools if needed.
        
        [Tasks]: T048, T049, T050
        """
        try:
            # Get conversation history for context (last 10 messages)
            history = conversation_history[-10:] if conversation_history else []
            
            # Process with Gemini to get intent and tool calls
            ai_response = self.gemini.process_user_input(
                user_input=user_message,
                conversation_history=history
            )
            
            response_text = ai_response.get('response', '')
            tool_calls = ai_response.get('tool_calls', [])
            
            # Execute tool calls if any
            tool_responses = []
            if tool_calls:
                tool_responses = self._execute_tool_calls(
                    tool_calls=tool_calls,
                    user_id=user_id,
                    authorization=authorization
                )
                
                # Augment response with tool execution results
                if tool_responses:
                    response_text = self._augment_response(response_text, tool_responses)
            
            return {
                'response': response_text,
                'tool_calls': tool_calls,
                'tool_responses': tool_responses
            }
            
        except Exception as e:
            logger.error(f"Error processing chat message: {e}", exc_info=True)
            return {
                'response': "I apologize, but I encountered an error processing your request. Please try again.",
                'tool_calls': [],
                'tool_responses': []
            }

    def _execute_tool_calls(
        self,
        tool_calls: List[Dict[str, Any]],
        user_id: str,
        authorization: str = None
    ) -> List[Dict[str, Any]]:
        """
        Execute MCP tool calls and return results.
        
        [Task]: T049
        """
        tool_responses = []
        
        for tool_call in tool_calls:
            try:
                tool_name = tool_call.get('name')
                arguments = tool_call.get('arguments', {})
                
                # Get the MCP tool
                mcp_tool = get_tool(tool_name)
                
                if not mcp_tool:
                    logger.warning(f"Tool not found: {tool_name}")
                    tool_responses.append({
                        'tool': tool_name,
                        'success': False,
                        'error': f"Tool '{tool_name}' not found"
                    })
                    continue
                
                # Add authorization to arguments if required
                if mcp_tool.requires_auth:
                    arguments['authorization'] = authorization or f"Bearer {user_id}"
                
                # Execute the tool
                result = mcp_tool.function(**arguments)
                
                # Log successful execution
                logger.info(f"Tool executed: {tool_name}, user_id: {user_id}")
                
                tool_responses.append({
                    'tool': tool_name,
                    'success': True,
                    'result': result
                })
                
            except MCPAuthError as e:
                logger.warning(f"Auth error for tool {tool_name}: {e.message}")
                tool_responses.append({
                    'tool': tool_name,
                    'success': False,
                    'error': f"Authentication failed: {e.message}"
                })
                
            except Exception as e:
                logger.error(f"Error executing tool {tool_name}: {e}", exc_info=True)
                tool_responses.append({
                    'tool': tool_name,
                    'success': False,
                    'error': str(e)
                })
        
        return tool_responses

    def _augment_response(
        self,
        response_text: str,
        tool_responses: List[Dict[str, Any]]
    ) -> str:
        """
        Augment AI response with tool execution results.
        
        [Task]: T050
        """
        # Count successful and failed tool executions
        successful = sum(1 for r in tool_responses if r.get('success'))
        failed = len(tool_responses) - successful
        
        # Add summary if multiple tools were executed
        if len(tool_responses) > 1:
            summary = f"\n\n[Executed {successful} action(s)"
            if failed > 0:
                summary += f", {failed} failed"
            summary += "]"
            response_text += summary
        
        # Add specific results for task operations
        for tool_response in tool_responses:
            if tool_response.get('success') and tool_response.get('result'):
                result = tool_response['result']
                
                # Extract task information if available
                if 'task' in result:
                    task = result['task']
                    task_title = task.get('title', 'unnamed task')
                    
                    if 'create_task' in str(tool_response.get('tool', '')):
                        response_text += f"\n\n✓ Task created: **{task_title}**"
                    elif 'complete_task' in str(tool_response.get('tool', '')):
                        status = "complete" if task.get('completed') else "incomplete"
                        response_text += f"\n\n✓ Task marked as **{status}**: {task_title}"
                    elif 'delete_task' in str(tool_response.get('tool', '')):
                        response_text += f"\n\n✓ Task deleted: {task_title}"
        
        return response_text

    def validate_intent(self, user_input: str) -> str:
        """
        Validate user intent using Gemini.
        
        [Task]: T050
        """
        try:
            intent = self.gemini.validate_intent(user_input)
            logger.info(f"Validated intent: {intent} for input: {user_input[:50]}...")
            return intent
        except Exception as e:
            logger.error(f"Error validating intent: {e}")
            return "other"

    def get_available_tools(self) -> List[Dict[str, Any]]:
        """
        Get list of available MCP tools for AI reference.
        
        [Task]: T049
        """
        return list_tools()


# Create singleton instance
chat_service = ChatService()
