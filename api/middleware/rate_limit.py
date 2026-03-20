"""
Rate limiting middleware — Redis sliding window.
"""
import time
import redis
import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    _redis = redis.Redis(host="redis", port=6379, decode_responses=True)
    _redis.ping()
except Exception:
    _redis = None

class RateLimiter:
    """Sliding window rate limiter using Redis sorted sets."""

    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds

    def is_allowed(self, key: str) -> bool:
        if _redis is None:
            return True
        try:
            now = time.time()
            window_start = now - self.window_seconds
            pipe = _redis.pipeline()
            full_key = f"rl:{key}"
            pipe.zremrangebyscore(full_key, 0, window_start)
            pipe.zadd(full_key, {str(now): now})
            pipe.zcard(full_key)
            pipe.expire(full_key, self.window_seconds + 1)
            results = pipe.execute()
            count = results[2]
            allowed = count <= self.max_requests
            if not allowed:
                logger.warning(f"[RateLimit] {key} exceeded {self.max_requests} req/{self.window_seconds}s")
            return allowed
        except Exception as e:
            logger.error(f"[RateLimit] Redis error: {e}")
            return True

    def remaining(self, key: str) -> int:
        if _redis is None:
            return self.max_requests
        try:
            now = time.time()
            window_start = now - self.window_seconds
            full_key = f"rl:{key}"
            _redis.zremrangebyscore(full_key, 0, window_start)
            count = _redis.zcard(full_key)
            return max(0, self.max_requests - count)
        except Exception:
            return self.max_requests


# Instâncias globais
api_limiter = RateLimiter(max_requests=200, window_seconds=60)
crew_limiter = RateLimiter(max_requests=10, window_seconds=60)
ai_limiter = RateLimiter(max_requests=50, window_seconds=60)


# ── ABA2: slowapi Limiter para FastAPI ──────────────────────────────────────

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import FastAPI

limiter = Limiter(key_func=get_remote_address, storage_uri="redis://redis:6379")

def setup_rate_limiting(app: FastAPI):
    """Registra limiter e handler de erro no app FastAPI."""
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
