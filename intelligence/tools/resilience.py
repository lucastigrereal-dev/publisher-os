"""
Resilience patterns: circuit breaker, retry with backoff, timeout wrapper.
"""
import asyncio
import time
import logging
from functools import wraps
from typing import Callable, Optional, Any

logger = logging.getLogger(__name__)

class CircuitBreakerOpen(Exception):
    pass

class CircuitBreaker:
    """Circuit breaker simples: open after N failures, half-open after cooldown."""
    def __init__(self, name: str, failure_threshold: int = 5, recovery_timeout: float = 60.0):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self._failures = 0
        self._last_failure_time: Optional[float] = None
        self._state = "closed"  # closed, open, half-open

    def _check(self):
        if self._state == "open":
            if time.time() - self._last_failure_time > self.recovery_timeout:
                self._state = "half-open"
                logger.info(f"[CB:{self.name}] half-open")
            else:
                raise CircuitBreakerOpen(f"Circuit {self.name} is OPEN")

    def _on_success(self):
        self._failures = 0
        self._state = "closed"

    def _on_failure(self):
        self._failures += 1
        self._last_failure_time = time.time()
        if self._failures >= self.failure_threshold:
            self._state = "open"
            logger.warning(f"[CB:{self.name}] OPEN after {self._failures} failures")

    @property
    def state(self) -> str:
        return self._state

    async def call(self, coro):
        self._check()
        try:
            result = await coro
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise

def resilient_tool(
    max_retries: int = 3,
    backoff_base: float = 2.0,
    timeout_seconds: float = 60.0,
    circuit_breaker: Optional[CircuitBreaker] = None,
):
    """Decorator para tools com retry, timeout e circuit breaker opcionais."""
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        async def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(max_retries + 1):
                try:
                    coro = fn(*args, **kwargs)
                    if asyncio.iscoroutine(coro):
                        if circuit_breaker:
                            result = await circuit_breaker.call(asyncio.wait_for(coro, timeout=timeout_seconds))
                        else:
                            result = await asyncio.wait_for(coro, timeout=timeout_seconds)
                    else:
                        result = coro
                    return result
                except CircuitBreakerOpen:
                    raise
                except asyncio.TimeoutError:
                    last_error = f"Timeout {timeout_seconds}s (attempt {attempt+1})"
                    logger.warning(f"[{fn.__name__}] {last_error}")
                except Exception as e:
                    last_error = str(e)
                    logger.warning(f"[{fn.__name__}] attempt {attempt+1} failed: {e}")

                if attempt < max_retries:
                    wait = backoff_base ** attempt
                    await asyncio.sleep(wait)

            raise RuntimeError(f"[{fn.__name__}] failed after {max_retries+1} attempts: {last_error}")
        return wrapper
    return decorator


# Instâncias globais de circuit breakers para serviços externos
_breakers: dict[str, CircuitBreaker] = {}

def get_circuit_breaker(service: str) -> CircuitBreaker:
    if service not in _breakers:
        _breakers[service] = CircuitBreaker(name=service)
    return _breakers[service]


# ── ABA2: simple sync retry decorator + pixabay fallback ──────────────────────

def resilient_tool(fallback_fn=None, max_attempts=3, min_wait=1, max_wait=10):
    """Decorator para @tool wrappers: retry + fallback automático."""
    from functools import wraps
    import time as _time
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            last_error = None
            while attempts < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    last_error = e
                    logger.warning(f"[{func.__name__}] Attempt {attempts}/{max_attempts} failed: {e}")
                    if attempts < max_attempts:
                        _time.sleep(min(min_wait * (2 ** (attempts - 1)), max_wait))
            if fallback_fn:
                logger.info(f"[{func.__name__}] Using fallback after {max_attempts} failures")
                return fallback_fn(*args, **kwargs)
            return f"Error after {max_attempts} attempts: {last_error}"
        return wrapper
    return decorator


def pixabay_footage_fallback(query: str, *args, **kwargs) -> str:
    """Fallback: Pixabay API (gratuito, resolve Pexels 403)."""
    import os, json
    try:
        import httpx
        r = httpx.get("https://pixabay.com/api/videos/",
                      params={"key": os.getenv("PIXABAY_API_KEY", ""), "q": query, "per_page": 5},
                      timeout=10)
        if r.status_code == 200:
            return json.dumps({"source": "pixabay", "videos": r.json().get("hits", [])})
    except Exception:
        pass
    return json.dumps({"source": "fallback",
                       "url": f"https://coverr.co/s/{query.replace(' ', '-')}",
                       "note": "Manual search needed"})
