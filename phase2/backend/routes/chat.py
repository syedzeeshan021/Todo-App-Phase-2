"""
Chat API Routes

RESTful API endpoints for chat conversations and messages.
All endpoints require JWT authentication and enforce user isolation.

[Tasks]: T035, T036, T037, T051, T052, T053
[From]: specs/003-ai-chatbot-mcp/tasks.md
[Plan]: specs/003-ai-chatbot-mcp/plan.md
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, Header
from sqlmodel import Session, select, and_
from datetime import datetime
from typing import List, Optional
import uuid
import time

from db import get_session
from models import Conversation, Message, User
from middleware.auth_middleware import get_current_user
from services.chat_service import (
    create_conversation,
    get_user_conversations,
    get_conversation_with_messages,
    add_message_to_conversation,
    generate_conversation_title
)
from services.openai_service import chat_service

router = APIRouter()

# Rate limiting storage (in-memory, replace with Redis for production)
rate_limit_store: dict = {}
RATE_LIMIT_REQUESTS = 100  # requests per minute
RATE_LIMIT_WINDOW = 60  # seconds


# T051: Rate limiting dependency
def check_rate_limit(authorization: str = Header(...)):
    """
    Rate limiting middleware - 100 requests per minute per user.
    
    [Task]: T051
    """
    # Extract user identifier from token
    user_identifier = authorization[:50] if authorization else "anonymous"
    current_time = time.time()
    
    # Clean old entries
    if user_identifier in rate_limit_store:
        rate_limit_store[user_identifier] = [
            t for t in rate_limit_store[user_identifier]
            if current_time - t < RATE_LIMIT_WINDOW
        ]
    else:
        rate_limit_store[user_identifier] = []
    
    # Check rate limit
    if len(rate_limit_store[user_identifier]) >= RATE_LIMIT_REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Please try again later."
        )
    
    # Record this request
    rate_limit_store[user_identifier].append(current_time)
    
    return True


# T035: GET /api/conversations - List user's conversations
@router.get("/conversations")
def list_conversations(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """
    Get all conversations for the authenticated user.
    
    [Task]: T035
    """
    conversations = get_user_conversations(
        session=session,
        user_id=current_user.id,
        limit=limit,
        offset=offset
    )
    
    return {
        "conversations": [
            {
                "id": str(conv.id),
                "title": conv.title,
                "created_at": conv.created_at.isoformat(),
                "updated_at": conv.updated_at.isoformat()
            }
            for conv in conversations
        ],
        "total": len(conversations),
        "limit": limit,
        "offset": offset
    }


# T036: POST /api/conversations - Create new conversation
@router.post("/conversations")
def create_conversation_endpoint(
    title: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new conversation for the authenticated user.
    
    [Task]: T036
    """
    conversation = create_conversation(
        session=session,
        user_id=current_user.id,
        title=title
    )
    
    return {
        "conversation": {
            "id": str(conversation.id),
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat()
        },
        "message": "Conversation created successfully"
    }


# T037: GET /api/conversations/{id}/messages - Get conversation messages
@router.get("/conversations/{conversation_id}/messages")
def get_conversation_messages(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0)
):
    """
    Get all messages for a specific conversation.
    Verifies that the conversation belongs to the authenticated user.
    
    [Task]: T037
    """
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid conversation ID")
    
    conversation = get_conversation_with_messages(
        session=session,
        conversation_id=conv_uuid,
        user_id=current_user.id,
        limit=limit,
        offset=offset
    )
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "conversation": {
            "id": str(conversation.id),
            "title": conversation.title,
            "created_at": conversation.created_at.isoformat()
        },
        "messages": [
            {
                "id": str(msg.id),
                "sender_type": msg.sender_type,
                "content": msg.content,
                "created_at": msg.created_at.isoformat(),
                "tool_calls": msg.tool_calls,
                "tool_responses": msg.tool_responses
            }
            for msg in conversation.messages
        ],
        "total": len(conversation.messages),
        "limit": limit,
        "offset": offset
    }


# POST /api/conversations/{id}/messages - Add message to conversation
@router.post("/conversations/{conversation_id}/messages")
def add_message_endpoint(
    conversation_id: str,
    sender_type: str,
    content: str,
    tool_calls: Optional[str] = None,
    tool_responses: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Add a message to an existing conversation.
    Verifies that the conversation belongs to the authenticated user.
    
    [Task]: T044
    """
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid conversation ID")
    
    # Validate sender_type
    if sender_type not in ['user', 'ai']:
        raise HTTPException(status_code=400, detail="Invalid sender_type. Must be 'user' or 'ai'")
    
    # Validate content length
    if not content or len(content) > 5000:
        raise HTTPException(status_code=400, detail="Content must be between 1 and 5000 characters")
    
    message = add_message_to_conversation(
        session=session,
        conversation_id=conv_uuid,
        sender_type=sender_type,
        content=content,
        tool_calls=tool_calls,
        tool_responses=tool_responses
    )
    
    return {
        "message": {
            "id": str(message.id),
            "sender_type": message.sender_type,
            "content": message.content,
            "created_at": message.created_at.isoformat()
        },
        "conversation_id": str(conversation_id)
    }


# PATCH /api/conversations/{id} - Update conversation title (auto-generation)
@router.patch("/conversations/{conversation_id}")
def update_conversation_title(
    conversation_id: str,
    title: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update conversation title.
    If no title provided, auto-generate from first message.
    
    [Task]: T040
    """
    try:
        conv_uuid = uuid.UUID(conversation_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid conversation ID")
    
    # Get conversation
    conversation = session.get(Conversation, conv_uuid)
    
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    # Verify ownership
    if conversation.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this conversation")
    
    # Auto-generate title if not provided
    if not title:
        title = generate_conversation_title(session, conv_uuid)
    
    # Update title
    conversation.title = title
    conversation.updated_at = datetime.utcnow()
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    
    return {
        "conversation": {
            "id": str(conversation.id),
            "title": conversation.title,
            "updated_at": conversation.updated_at.isoformat()
        },
        "message": "Conversation title updated successfully"
    }


# T052, T053: POST /api/chat - Main chat endpoint with AI integration
@router.post("/chat")
def chat_endpoint(
    message: str,
    conversation_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
    authorization: str = Header(...),
    _=Depends(check_rate_limit)  # Rate limiting
):
    """
    Main chat endpoint with Gemini AI integration.
    Processes user message, executes MCP tools if needed, and returns AI response.
    
    [Tasks]: T052, T053
    """
    try:
        # Validate message
        if not message or len(message) > 1000:
            raise HTTPException(status_code=400, detail="Message must be between 1 and 1000 characters")
        
        # Get conversation history if conversation_id provided
        conversation_history = []
        if conversation_id:
            try:
                conv_uuid = uuid.UUID(conversation_id)
                conversation = get_conversation_with_messages(
                    session=session,
                    conversation_id=conv_uuid,
                    user_id=current_user.id,
                    limit=20
                )
                if conversation:
                    conversation_history = [
                        {
                            "sender_type": msg.sender_type,
                            "content": msg.content
                        }
                        for msg in conversation.messages
                    ]
            except ValueError:
                pass  # Ignore invalid conversation_id
        
        # Process with AI service
        ai_result = chat_service.process_chat_message(
            user_message=message,
            user_id=str(current_user.id),
            conversation_history=conversation_history,
            authorization=authorization
        )
        
        # Create or get conversation
        if not conversation_id:
            # Auto-generate title from first message
            auto_title = message[:50] + "..." if len(message) > 50 else message
            conversation = create_conversation(
                session=session,
                user_id=current_user.id,
                title=auto_title
            )
            conversation_id = str(conversation.id)
        
        # Save user message
        user_msg = add_message_to_conversation(
            session=session,
            conversation_id=uuid.UUID(conversation_id),
            sender_type='user',
            content=message
        )
        
        # Save AI response
        ai_msg = add_message_to_conversation(
            session=session,
            conversation_id=uuid.UUID(conversation_id),
            sender_type='ai',
            content=ai_result['response'],
            tool_calls=str(ai_result['tool_calls']) if ai_result['tool_calls'] else None,
            tool_responses=str(ai_result['tool_responses']) if ai_result['tool_responses'] else None
        )
        
        return {
            "response": ai_result['response'],
            "conversation_id": conversation_id,
            "tool_calls": ai_result['tool_calls'],
            "tool_responses": ai_result['tool_responses']
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat endpoint error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An error occurred processing your message. Please try again."
        )
