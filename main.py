"""Main application entry point."""

import uvicorn
import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.api import app
from src.config import settings

if __name__ == "__main__":
    print(f"Starting Content-Cleaner API on {settings.host}:{settings.port}")
    print(f"Swagger docs will be available at: http://localhost:{settings.port}/docs")
    print(f"Web GUI will be available at: http://localhost:{settings.port}/gui")

    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level="info"
    )
