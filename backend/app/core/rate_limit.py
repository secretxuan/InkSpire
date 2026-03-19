"""
Rate limiting middleware for API endpoints

Uses in-memory storage for rate limiting. In production, use Redis.
"""

from fastapi import Request, HTTPException, status
from datetime import datetime, timedelta
from typing import Dict, Tuple
import asyncio

from collections import defaultdict


class RateLimiter:
    """
    Simple in-memory rate limiter

    In production, use Redis-based rate limiting for distributed systems
    """

    def __init__(self):
        # Store request counts: {key: [(timestamp, count), ...]}
        self.requests: Dict[str, list] = defaultdict(list)
        # Clean up old entries periodically
        self._cleanup_task = None

    async def check_rate_limit(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> bool:
        """
        Check if the request is within rate limit

        Args:
            key: Unique identifier for rate limiting (e.g., user_id, IP)
            max_requests: Maximum number of requests allowed
            window_seconds: Time window in seconds

        Returns:
            True if request is allowed, False otherwise
        """
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=window_seconds)

        # Clean old requests
        self.requests[key] = [
            ts for ts in self.requests[key]
            if ts > window_start
        ]

        # Check if limit exceeded
        if len(self.requests[key]) >= max_requests:
            return False

        # Add current request
        self.requests[key].append(now)
        return True

    def get_remaining_requests(
        self,
        key: str,
        max_requests: int,
        window_seconds: int
    ) -> int:
        """Get remaining requests for the key"""
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=window_seconds)

        # Clean old requests
        self.requests[key] = [
            ts for ts in self.requests[key]
            if ts > window_start
        ]

        return max(0, max_requests - len(self.requests[key]))


# Global rate limiter instance
rate_limiter = RateLimiter()


async def rate_limit_middleware(
    request: Request,
    max_requests: int = 100,
    window_seconds: int = 60
):
    """
    Rate limiting middleware

    Args:
        request: FastAPI request object
        max_requests: Maximum requests per window
        window_seconds: Time window in seconds

    Raises:
        HTTPException if rate limit exceeded
    """
    # Get client identifier
    user_id = request.state.user if hasattr(request.state, 'user') else None
    client_ip = request.client.host

    # Use user_id if available, otherwise use IP
    key = f"user:{user_id}" if user_id else f"ip:{client_ip}"

    # Check rate limit
    if not await rate_limiter.check_rate_limit(key, max_requests, window_seconds):
        remaining = rate_limiter.get_remaining_requests(key, max_requests, window_seconds)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": "Rate limit exceeded",
                "remaining_requests": remaining,
                "window_seconds": window_seconds
            }
        )
