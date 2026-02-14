"""
Database initialization script for the Todo application
Creates all necessary tables including new Conversation and Message models
"""
from sqlmodel import SQLModel
from db import engine
from models import User, Task, Conversation, Message

def create_db_and_tables():
    """Create all database tables."""
    print("Creating database tables...")
    SQLModel.metadata.create_all(engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    create_db_and_tables()