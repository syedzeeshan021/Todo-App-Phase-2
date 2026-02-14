"""
Chat API routes for the AI-powered todo chatbot
Handles natural language processing and task management via AI agent
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from db import get_session
from models import User, Conversation, Message
from middleware.auth_middleware import get_current_user
from services.ai.gemini_client import gemini_client
from tools.add_task_tool import AddTaskTool
from tools.list_tasks_tool import ListTasksTool
from tools.update_task_tool import UpdateTaskTool
from tools.complete_task_tool import CompleteTaskTool
from tools.delete_task_tool import DeleteTaskTool
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid


router = APIRouter(prefix="/api/users", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    id: str
    conversation_id: str
    message: str
    tool_calls: List[Dict[str, Any]]
    timestamp: datetime


@router.post("/users/{user_id}/chat")
async def chat_with_ai(
    user_id: str,
    chat_request: ChatRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    Process a natural language message from the user and return an appropriate response with any tool calls needed.
    """
    # Verify that the user_id in the URL matches the authenticated user
    if str(current_user.id) != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access this chat")
    
    try:
        # Get or create conversation
        conversation = None
        if chat_request.conversation_id:
            try:
                conv_uuid = uuid.UUID(chat_request.conversation_id)
                conversation = session.exec(
                    select(Conversation)
                    .where(Conversation.id == conv_uuid, Conversation.user_id == current_user.id)
                ).first()
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid conversation ID format")
        
        if not conversation:
            # Create a new conversation
            conversation = Conversation(
                user_id=current_user.id,
                title=chat_request.message[:50] + "..." if len(chat_request.message) > 50 else chat_request.message
            )
            session.add(conversation)
            session.commit()
            session.refresh(conversation)
        
        # Create a message record for the user's input
        user_message = Message(
            conversation_id=conversation.id,
            sender_type="user",
            content=chat_request.message
        )
        session.add(user_message)
        session.commit()
        
        # Get conversation history for context
        conversation_history = session.exec(
            select(Message)
            .where(Message.conversation_id == conversation.id)
            .order_by(Message.created_at.asc())
        ).all()
        
        # Process the user input with the AI
        ai_response = await gemini_client.process_user_input(
            user_input=chat_request.message,
            conversation_history=[{
                'sender_type': msg.sender_type,
                'content': msg.content
            } for msg in conversation_history]
        )
        
        # Process any tool calls from the AI response
        tool_results = []
        if ai_response.get("tool_calls"):
            for tool_call in ai_response["tool_calls"]:
                tool_name = tool_call.get("name")
                tool_args = tool_call.get("arguments", {})
                
                # Execute the appropriate tool based on the name
                if tool_name == "add_task":
                    tool = AddTaskTool(session, current_user)
                    result = await tool.run(
                        title=tool_args.get("title", ""),
                        description=tool_args.get("description")
                    )
                    tool_results.append(result)
                
                elif tool_name == "list_tasks":
                    tool = ListTasksTool(session, current_user)
                    result = await tool.run(
                        status=tool_args.get("status", "all"),
                        limit=tool_args.get("limit", 50),
                        offset=tool_args.get("offset", 0)
                    )
                    tool_results.append(result)
                
                elif tool_name == "update_task":
                    tool = UpdateTaskTool(session, current_user)
                    result = await tool.run(
                        task_id=tool_args.get("task_id", ""),
                        title=tool_args.get("title"),
                        description=tool_args.get("description")
                    )
                    tool_results.append(result)
                
                elif tool_name == "complete_task":
                    tool = CompleteTaskTool(session, current_user)
                    result = await tool.run(
                        task_id=tool_args.get("task_id", ""),
                        completed=tool_args.get("completed", True)
                    )
                    tool_results.append(result)
                
                elif tool_name == "delete_task":
                    tool = DeleteTaskTool(session, current_user)
                    result = await tool.run(task_id=tool_args.get("task_id", ""))
                    tool_results.append(result)
                
                else:
                    tool_results.append({
                        "success": False,
                        "message": f"Unknown tool: {tool_name}"
                    })
        
        # Create a message record for the AI's response
        ai_message = Message(
            conversation_id=conversation.id,
            sender_type="ai",
            content=ai_response["response"],
            tool_calls=str(ai_response.get("tool_calls", [])),
            tool_responses=str(tool_results)
        )
        session.add(ai_message)
        session.commit()
        
        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        session.add(conversation)
        session.commit()
        
        # Return the AI response with tool results
        return ChatResponse(
            id=str(ai_message.id),
            conversation_id=str(conversation.id),
            message=ai_response["response"],
            tool_calls=ai_response.get("tool_calls", []),
            timestamp=ai_message.created_at
        )
        
    except Exception as e:
        # Handle any errors during chat processing
        session.rollback()
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


@router.get("/users/{user_id}/conversations")
async def get_user_conversations(
    user_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    Get a list of conversations for the user
    """
    # Verify that the user_id in the URL matches the authenticated user
    if str(current_user.id) != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access these conversations")
    
    try:
        conversations = session.exec(
            select(Conversation)
            .where(Conversation.user_id == current_user.id)
            .order_by(Conversation.updated_at.desc())
        ).all()
        
        return {
            "conversations": [
                {
                    "id": str(conv.id),
                    "title": conv.title,
                    "created_at": conv.created_at.isoformat(),
                    "updated_at": conv.updated_at.isoformat()
                }
                for conv in conversations
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving conversations: {str(e)}")


@router.get("/users/{user_id}/conversations/{conversation_id}/messages")
async def get_conversation_messages(
    user_id: str,
    conversation_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """
    Get messages from a specific conversation
    """
    # Verify that the user_id in the URL matches the authenticated user
    if str(current_user.id) != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to access these messages")
    
    try:
        # Validate conversation_id
        try:
            conv_uuid = uuid.UUID(conversation_id)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid conversation ID format")
        
        # Verify that the conversation belongs to the user
        conversation = session.exec(
            select(Conversation)
            .where(Conversation.id == conv_uuid, Conversation.user_id == current_user.id)
        ).first()
        
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        # Get messages for the conversation
        messages = session.exec(
            select(Message)
            .where(Message.conversation_id == conv_uuid)
            .order_by(Message.created_at.asc())
        ).all()
        
        return {
            "messages": [
                {
                    "id": str(msg.id),
                    "sender_type": msg.sender_type,
                    "content": msg.content,
                    "created_at": msg.created_at.isoformat(),
                    "tool_calls": msg.tool_calls,
                    "tool_responses": msg.tool_responses
                }
                for msg in messages
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving messages: {str(e)}")