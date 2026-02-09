from sqlmodel import SQLModel
from db import engine
from models import User, Task  # Import all models to register them with SQLModel

def create_tables():
    """Create all database tables."""
    print("Creating database tables...")
    SQLModel.metadata.create_all(engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    create_tables()