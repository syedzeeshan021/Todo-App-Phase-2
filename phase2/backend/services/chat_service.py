"""
Chat Service

Business logic for conversation and message operations.
Handles user isolation, title generation, and data persistence.

[Tasks]: T038, T039, T040
[From]: specs/003-ai-chatbot-mcp/tasks.md
[Plan]: specs/003-ai-chatbot-mcp/plan.md
"""

from sqlmodel import Session, select, and_
from datetime import datetime
from typing import List, Optional
import uuid

from models import Conversation, Message


# T038: Create conversation
def create_conversation(
    session: Session,
    user_id: uuid.UUID,
    title: Optional[str] = None
) -> Conversation:
    """
    Create a new conversation for a user.
    
    [Task]: T038
    """
    conversation = Conversation(
        user_id=user_id,
        title=title,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    
    return conversation


# T039: Get user's conversations (with user isolation)
def get_user_conversations(
    session: Session,
    user_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0
) -> List[Conversation]:
    """
    Get all conversations for a user with pagination.
    Enforces user isolation - users can only see their own conversations.
    
    [Task]: T039
    """
    statement = (
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .offset(offset)
        .limit(limit)
    )
    
    conversations = session.exec(statement).all()
    return list(conversations)


# T039: Get conversation with messages (with user isolation)
def get_conversation_with_messages(
    session: Session,
    conversation_id: uuid.UUID,
    user_id: uuid.UUID,
    limit: int = 100,
    offset: int = 0
) -> Optional[Conversation]:
    """
    Get a conversation with its messages.
    Enforces user isolation - users can only access their own conversations.
    
    [Task]: T039
    """
    # First, get the conversation with user isolation
    conversation = session.get(Conversation, conversation_id)
    
    if not conversation:
        return None
    
    # Verify ownership
    if conversation.user_id != user_id:
        return None  # Return None instead of raising exception for security
    
    # Get messages for this conversation
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .offset(offset)
        .limit(limit)
    )
    
    messages = session.exec(statement).all()
    conversation.messages = list(messages)  # type: ignore
    
    return conversation


# T044: Add message to conversation
def add_message_to_conversation(
    session: Session,
    conversation_id: uuid.UUID,
    sender_type: str,
    content: str,
    tool_calls: Optional[str] = None,
    tool_responses: Optional[str] = None
) -> Message:
    """
    Add a message to an existing conversation.
    Updates the conversation's updated_at timestamp.
    
    [Task]: T044
    """
    message = Message(
        conversation_id=conversation_id,
        sender_type=sender_type,
        content=content,
        tool_calls=tool_calls,
        tool_responses=tool_responses,
        created_at=datetime.utcnow()
    )
    
    session.add(message)
    
    # Update conversation timestamp
    conversation = session.get(Conversation, conversation_id)
    if conversation:
        conversation.updated_at = datetime.utcnow()
        session.add(conversation)
    
    session.commit()
    session.refresh(message)
    
    return message


# T040: Generate conversation title from first message
def generate_conversation_title(
    session: Session,
    conversation_id: uuid.UUID,
    max_length: int = 50
) -> str:
    """
    Auto-generate conversation title from the first user message.
    Truncates to max_length if needed.
    
    [Task]: T040
    """
    # Get first user message
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .where(Message.sender_type == 'user')
        .order_by(Message.created_at.asc())
        .limit(1)
    )
    
    first_message = session.exec(statement).first()
    
    if not first_message:
        return "New Conversation"
    
    # Generate title from message content
    title = first_message.content.strip()
    
    # Truncate if too long
    if len(title) > max_length:
        title = title[:max_length - 3] + "..."
    
    # Capitalize first letter
    if title:
        title = title[0].upper() + title[1:]
    
    return title


# T045: Delete conversation (for future use)
def delete_conversation(
    session: Session,
    conversation_id: uuid.UUID,
    user_id: uuid.UUID
) -> bool:
    """
    Delete a conversation and all its messages.
    Verifies ownership before deletion.
    
    [Task]: T045
    """
    conversation = session.get(Conversation, conversation_id)
    
    if not conversation:
        return False
    
    # Verify ownership
    if conversation.user_id != user_id:
        return False
    
    # Delete all messages first
    delete_statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
    )
    messages = session.exec(delete_statement)
    for message in messages:
        session.delete(message)
    
    # Delete conversation
    session.delete(conversation)
    session.commit()
    
    return True
