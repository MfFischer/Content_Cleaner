"""Authentication and authorization functionality."""

import logging
from fastapi import HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.config import settings

logger = logging.getLogger(__name__)

# Security scheme for Bearer token
security = HTTPBearer()


async def verify_token(credentials: HTTPAuthorizationCredentials = Security(security)) -> str:
    """
    Verify the Bearer token from Authorization header.
    
    Args:
        credentials: HTTP Authorization credentials
        
    Returns:
        The verified token
        
    Raises:
        HTTPException: 401 for invalid/missing token, 403 for blocked token
    """
    if not credentials:
        logger.warning("Missing authorization credentials")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = credentials.credentials
    
    # Validate token against configured API token
    if token != settings.api_token:
        logger.warning("Invalid API token provided", extra={"token_prefix": token[:8] + "..."})
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Token is valid
    logger.info("API token validated successfully")
    return token
