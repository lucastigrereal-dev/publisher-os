"""
Instagram Rate Limiter - Redis Sliding Window.
Limita chamadas por conta para fluxos de publicacao real.
"""

import time
from typing import Tuple

import redis.asyncio as redis


class InstagramRateLimiter:
    def __init__(self, redis_url: str = "redis://redis:6379"):
        self.redis = redis.from_url(redis_url)
        self.window_seconds = 3600
        self.max_calls = 195

    async def check_and_consume(self, account_id: str) -> Tuple[bool, int]:
        key = f"ig_rate:{account_id}"
        now = time.time()
        window_start = now - self.window_seconds

        async with self.redis.pipeline(transaction=True) as pipe:
            pipe.zremrangebyscore(key, 0, window_start)
            pipe.zcard(key)
            pipe.zadd(key, {str(now): now})
            pipe.expire(key, self.window_seconds + 60)
            results = await pipe.execute()

        current_count = results[1]
        if current_count >= self.max_calls:
            await self.redis.zrem(key, str(now))
            oldest = await self.redis.zrange(key, 0, 0, withscores=True)
            if oldest:
                wait_seconds = int(oldest[0][1] + self.window_seconds - now) + 1
                return False, wait_seconds
            return False, 60

        remaining = self.max_calls - current_count - 1
        return True, remaining

    async def wait_for_slot(self, account_id: str, max_wait: int = 300):
        import asyncio

        wait = 1
        while True:
            can_proceed, info = await self.check_and_consume(account_id)
            if can_proceed:
                return True
            if info > max_wait:
                raise Exception(
                    f"Account {account_id} bloqueada por {info}s (excede max_wait de {max_wait}s)"
                )
            await asyncio.sleep(min(wait, info))
            wait = min(wait * 2, 60)

    async def get_remaining_quota(self, account_id: str) -> int:
        key = f"ig_rate:{account_id}"
        now = time.time()
        window_start = now - self.window_seconds
        await self.redis.zremrangebyscore(key, 0, window_start)
        current_count = await self.redis.zcard(key)
        return max(0, self.max_calls - current_count)

    async def close(self):
        await self.redis.aclose()
