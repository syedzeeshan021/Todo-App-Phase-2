from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from db import engine
import routes.auth as auth
import routes.tasks as tasks
import routes.users as users
import routes.chat as chat
import routes.categories as categories  # [Tasks]: T052-T058
import os
import uvicorn
import logging
import json
from datetime import datetime
from typing import Any

# Import models to register them with SQLModel
from models import User, Task, Conversation, Message, Category, TaskCategory

# Import middleware
from middleware.logging import StructuredLoggingMiddleware  # [Task]: T009
from middleware.rate_limiter import RateLimiterMiddleware  # [Task]: T010

# Configure structured JSON logging (T033, T034)
class StructuredFormatter(logging.Formatter):
    """
    Structured JSON logging formatter for production monitoring.
    
    Fields:
    - timestamp: ISO 8601 format
    - level: Log level (INFO, WARNING, ERROR)
    - message: Log message
    - user_id: User ID if available (redacted if PII)
    - action: Action being performed
    - duration: Operation duration in ms (if available)
    - status: Success/failure status
    
    [Tasks]: T033, T034
    """
    
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
        }
        
        # Add extra fields if present
        if hasattr(record, 'user_id'):
            # Redact PII - show only last 4 characters of UUID
            user_id = str(record.user_id)
            log_entry["user_id"] = f"***{user_id[-4:]}" if len(user_id) > 4 else "***"
        
        if hasattr(record, 'action'):
            log_entry["action"] = record.action
        
        if hasattr(record, 'duration'):
            log_entry["duration_ms"] = record.duration
        
        if hasattr(record, 'status'):
            log_entry["status"] = record.status
        
        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry)

# Setup root logger with structured formatter
def setup_logging():
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(StructuredFormatter())
    logger.addHandler(console_handler)
    
    return logger

logger = setup_logging()

app = FastAPI(title="Todo API", version="1.0.0")

# Register structured logging middleware (T009) - logs all requests as structured JSON
app.add_middleware(StructuredLoggingMiddleware)

# Register rate limiter middleware (T010) - limits auth endpoint attempts
app.add_middleware(RateLimiterMiddleware)

# Add request logging middleware (T033)
@app.middleware("http")
async def log_requests(request: Request, call_next):
    import time
    
    start_time = time.time()
    
    # Log request
    logger.info(
        f"{request.method} {request.url.path}",
        extra={
            "action": "request",
            "path": request.url.path,
            "method": request.method
        }
    )
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration_ms = (time.time() - start_time) * 1000
    
    # Log response
    logger.info(
        f"{request.method} {request.url.path} - {response.status_code}",
        extra={
            "action": "response",
            "path": request.url.path,
            "method": request.method,
            "status_code": response.status_code,
            "duration_ms": duration_ms
        }
    )
    
    return response

# Add CORS middleware to handle OPTIONS requests and cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Event handler to create tables on startup
@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
    logger.info("Database tables created successfully", extra={"action": "startup"})

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(tasks.router, prefix="/api/users", tags=["tasks"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(categories.router, prefix="/api/auth", tags=["categories"])  # [Tasks]: T052-T058

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo API"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)