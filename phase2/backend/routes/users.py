from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from db import get_session
from models import User
from middleware.auth_middleware import get_current_user
from typing import Optional
import uuid

router = APIRouter()

from pydantic import BaseModel
from datetime import datetime

class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    name: Optional[str] = None
    created_at: datetime

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)):
    # Verify that the requested user_id matches the authenticated user
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=401, detail="Not authorized to access this user info")
    
    # Return the current user's information
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        created_at=current_user.created_at
    )