"""FastAPI application with content cleaning endpoint."""

import logging
import json
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from src.models import CleanRequest, CleanResponse, ErrorResponse
from src.auth import verify_token
from src.middleware import check_rate_limit
from src.cleaner import content_cleaner
from src.config import settings

# Configure structured logging
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format='%(message)s'
)
logger = logging.getLogger(__name__)


# Custom JSON formatter for structured logging
class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
        }
        if hasattr(record, 'extra') and record.extra:
            log_entry.update(record.extra)
        return json.dumps(log_entry)


# Apply JSON formatter to root logger
for handler in logging.root.handlers:
    handler.setFormatter(JSONFormatter())


# Create FastAPI app with automatic OpenAPI documentation
app = FastAPI(
    title="Content-Cleaner API",
    description="API for cleaning text content from AI watermarks and unwanted characters",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc
)

# Add CORS middleware for web GUI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Mount static files for web GUI
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom exception handler for structured error responses."""
    logger.error(
        "HTTP exception occurred",
        extra={
            "status_code": exc.status_code,
            "detail": exc.detail,
            "path": request.url.path,
            "method": request.method
        }
    )
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "detail": None}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions."""
    logger.error(
        "Unexpected exception occurred",
        extra={
            "exception_type": type(exc).__name__,
            "exception_message": str(exc),
            "path": request.url.path,
            "method": request.method
        }
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error", "detail": None}
    )


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {"message": "Content-Cleaner API is running", "version": "1.0.0"}


@app.get("/gui", tags=["Web Interface"])
async def web_gui():
    """Serve the web GUI."""
    from fastapi.responses import FileResponse
    return FileResponse("static/index.html")


@app.post(
    "/clean",
    response_model=CleanResponse,
    responses={
        200: {"description": "Text successfully cleaned"},
        400: {"model": ErrorResponse, "description": "Invalid request format"},
        401: {"model": ErrorResponse, "description": "Missing or invalid API token"},
        403: {"model": ErrorResponse, "description": "Blocked API token"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
    },
    tags=["Content Cleaning"]
)
async def clean_text(
    request: Request,
    clean_request: CleanRequest,
    token: str = Depends(verify_token)
):
    """
    Clean text content by removing AI watermarks and unwanted characters.

    This endpoint removes:
    - Invisible Unicode characters (33+ specified characters)
    - Problematic HTML tags and inline styles
    - Control characters below U+001F
    - Normalizes dashes to single hyphen
    - Removes double spaces
    """
    # Check rate limit
    await check_rate_limit(request, token)
    
    try:
        # Clean the text
        cleaned_text = content_cleaner.clean_text(clean_request.text)
        
        logger.info(
            "Text cleaning request processed successfully",
            extra={
                "input_length": len(clean_request.text),
                "output_length": len(cleaned_text),
                "token_prefix": token[:8] + "..."
            }
        )
        
        return CleanResponse(clean=cleaned_text)
        
    except Exception as e:
        logger.error(
            "Error during text cleaning",
            extra={
                "error": str(e),
                "error_type": type(e).__name__,
                "token_prefix": token[:8] + "..."
            }
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error processing text content"
        )
