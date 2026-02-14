#!/usr/bin/env python3
"""
Simple test to isolate the signup endpoint issue
"""

from fastapi import FastAPI, Depends
from sqlmodel import Session
from routes.auth import signup, UserCreate
from db import get_session

# Create a minimal app to test the signup function directly
app = FastAPI()

@app.post("/test-signup")
def test_signup(user_data: UserCreate, session: Session = Depends(get_session)):
    return signup(user_data, session)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)