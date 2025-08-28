"""Middleware for rate limiting and request processing."""

import time
import logging
from collections import defaultdict, deque
from typing import Dict, Deque
from fastapi import Request, HTTPException, status
from src.config import settings

logger = logging.getLogger(__name__)


class RateLimiter:
    """Token-based rate limiter with sliding window."""
    
    def __init__(self):
        """Initialize rate limiter with token-based tracking."""
        # Store request timestamps per token
        self.requests: Dict[str, Deque[float]] = defaultdict(deque)
    
    def is_allowed(self, token: str) -> bool:
        """
        Check if request is allowed based on rate limit.
        
        Args:
            token: API token for rate limiting
            
        Returns:
            True if request is allowed, False otherwise
        """
        now = time.time()
        window_start = now - settings.rate_limit_window
        
        # Get request history for this token
        token_requests = self.requests[token]
        
        # Remove old requests outside the window
        while token_requests and token_requests[0] < window_start:
            token_requests.popleft()
        
        # Check if we're within the limit
        if len(token_requests) >= settings.rate_limit_requests:
            logger.warning(
                "Rate limit exceeded",
                extra={
                    "token_prefix": token[:8] + "...",
                    "requests_in_window": len(token_requests),
                    "limit": settings.rate_limit_requests
                }
            )
            return False
        
        # Add current request
        token_requests.append(now)
        
        logger.debug(
            "Rate limit check passed",
            extra={
                "token_prefix": token[:8] + "...",
                "requests_in_window": len(token_requests),
                "limit": settings.rate_limit_requests
            }
        )
        
        return True


# Global rate limiter instance
rate_limiter = RateLimiter()


async def check_rate_limit(request: Request, token: str) -> None:
    """
    Dependency to check rate limits for authenticated requests.
    
    Args:
        request: FastAPI request object
        token: Verified API token
        
    Raises:
        HTTPException: 429 if rate limit exceeded
    """
    if not rate_limiter.is_allowed(token):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Maximum {settings.rate_limit_requests} requests per {settings.rate_limit_window} seconds.",
            headers={"Retry-After": str(settings.rate_limit_window)}
        )
