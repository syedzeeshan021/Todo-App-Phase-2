#!/usr/bin/env python3
"""
Debug server to identify the exact error in the authentication endpoints
"""

import sys
import traceback
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging

# Set up logging to see detailed error information
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Add exception handler to catch and log all errors
def handle_exception(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}")
    logger.error(f"Traceback: {''.join(traceback.format_tb(exc.__traceback__))}")
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "error": str(exc)}
    )

try:
    # Import the main app
    from main import app
    print("Main app imported successfully")
    
    # Add exception handler
    app.add_exception_handler(Exception, handle_exception)
    
    # Try to import the routes that might be causing issues
    from routes import auth
    print("Auth routes imported successfully")
    
    from routes import tasks
    print("Task routes imported successfully")
    
    from routes import users
    print("User routes imported successfully")
    
    # Try to make a simple call to see if there's an issue with the auth module
    print("Testing basic functionality...")
    
    # If everything imports correctly, the issue might be at runtime
    # when a specific endpoint is called
    
    print("Server setup appears to be working. Starting server...")
    
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5000, log_level="debug")
    
except ImportError as e:
    print(f"Import error occurred: {e}")
    traceback.print_exc()
    sys.exit(1)
except Exception as e:
    print(f"General error occurred: {e}")
    traceback.print_exc()
    sys.exit(1)