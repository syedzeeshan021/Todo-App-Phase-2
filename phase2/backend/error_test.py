#!/usr/bin/env python3
"""
Test script to isolate the exact error in the auth route
"""

import sys
import traceback
from routes.auth import signup
from models import UserCreate
from db import get_session
from sqlmodel import Session

def test_signup_directly():
    print("Testing signup function directly...")
    
    # Create test user data
    user_data = UserCreate(
        email="test@example.com",
        password="TestPass123!",
        name="Test User"
    )
    
    # Get a session
    session_gen = get_session()
    session = next(session_gen)
    
    try:
        result = signup(user_data, session)
        print(f"Signup succeeded: {result}")
    except Exception as e:
        print(f"Signup failed with error: {e}")
        print("Full traceback:")
        traceback.print_exc()
    finally:
        # Close the session
        session.close()

if __name__ == "__main__":
    test_signup_directly()