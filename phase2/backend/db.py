from sqlmodel import create_engine, Session
from config import settings
from typing import Generator
import urllib.parse
import re

# Parse the database URL to handle SSL parameters properly
def create_db_engine():
    # For Neon, we need to ensure proper SSL settings
    if settings.DATABASE_URL.startswith("postgresql://"):
        # Replace with postgresql+psycopg2 to ensure proper driver usage
        db_url = settings.DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")
    else:
        db_url = settings.DATABASE_URL
    
    # Handle channel_binding parameter which can cause connection issues with Neon
    if "channel_binding=" in db_url:
        # Remove channel_binding parameter as it can cause SSL connection issues
        import re
        db_url = re.sub(r'&?channel_binding=[^&]*', '', db_url)
        # Ensure sslmode is still set
        if "?sslmode=" not in db_url and "&sslmode=" not in db_url:
            if "?" in db_url:
                db_url += "&sslmode=require"
            else:
                db_url += "?sslmode=require"
    elif "?sslmode=" not in db_url and "options=" not in db_url:
        if "?" in db_url:
            db_url += "&sslmode=require"
        else:
            db_url += "?sslmode=require"
    
    return create_engine(
        db_url,
        echo=True,
        pool_pre_ping=True,  # Verify connections before use
        pool_recycle=300,    # Recycle connections every 5 minutes
        pool_size=10,
        max_overflow=20,
        connect_args={
            "sslmode": "require",
            "connect_timeout": 10
        }
    )

engine = create_db_engine()

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session