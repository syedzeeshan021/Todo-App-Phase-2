#!/usr/bin/env python3
"""
Debug script to test the authentication functionality
"""

from sqlmodel import SQLModel, Field, create_engine, Session
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime, timedelta
import bcrypt
import jwt
from config import settings

# Test model definitions
class User(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(unique=True, nullable=False, max_length=255)
    name: Optional[str] = Field(default=None, max_length=255)
    password_hash: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

# Test the JWT encoding functionality
def test_jwt_encoding():
    print("Testing JWT encoding functionality...")
    
    # Create a test payload
    payload = {
        "jti": "test-user-id",
        "sub": "test-user-id",
        "email": "test@example.com",
        "name": "Test User",
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(days=7)
    }
    
    print(f"Secret from config: {settings.BETTER_AUTH_SECRET}")
    
    try:
        # Try to encode the JWT
        access_token = jwt.encode(payload, settings.BETTER_AUTH_SECRET, algorithm="HS256")
        print(f"JWT encoding successful: {access_token[:50]}...")
        return True
    except Exception as e:
        print(f"Error during JWT encoding: {e}")
        return False

# Test password hashing
def test_password_hashing():
    print("\nTesting password hashing functionality...")
    
    try:
        password = "TestPassword123!"
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        print(f"Password hashing successful: {hashed[:50]}...")
        return True
    except Exception as e:
        print(f"Error during password hashing: {e}")
        return False

if __name__ == "__main__":
    print("Running authentication functionality tests...\n")
    
    jwt_success = test_jwt_encoding()
    hash_success = test_password_hashing()
    
    if jwt_success and hash_success:
        print("\n✓ All authentication functionality tests passed!")
    else:
        print("\n✗ Some authentication functionality tests failed!")