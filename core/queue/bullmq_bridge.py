"""
BullMQ Bridge - FastAPI -> Redis -> Node.js Worker.
Enfileira jobs de publicacao no formato esperado pelo BullMQ.
"""

import json
import time
import uuid
from typing import Any, Dict, Optional

import redis.asyncio as redis

BULL_JOB_PREFIX = "bull"
QUEUE_NAME = "instagram-publish"


async def enqueue_publish_job(
    account_id: str,
    post_data: Dict[str, Any],
    delay_ms: int = 0,
    redis_url: str = "redis://redis:6379",
) -> str:
    r = redis.from_url(redis_url)
    job_id = str(uuid.uuid4())
    job_key = f"{BULL_JOB_PREFIX}:{QUEUE_NAME}:{job_id}"
    score = (time.time() * 1000) + delay_ms

    job_payload = {
        "id": job_id,
        "name": "publish-post",
        "data": json.dumps({"accountId": account_id, "postData": post_data}),
        "opts": json.dumps(
            {
                "attempts": 3,
                "backoff": {"type": "exponential", "delay": 5000},
            }
        ),
        "timestamp": int(time.time() * 1000),
        "processedOn": 0,
        "finishedOn": 0,
        "returnvalue": "",
        "stacktrace": "[]",
        "attemptsMade": 0,
        "failedReason": "",
    }

    async with r.pipeline() as pipe:
        pipe.hset(job_key, mapping=job_payload)
        if delay_ms > 0:
            pipe.zadd(f"{BULL_JOB_PREFIX}:{QUEUE_NAME}:delayed", {job_id: score})
        else:
            pipe.lpush(f"{BULL_JOB_PREFIX}:{QUEUE_NAME}:wait", job_id)
        await pipe.execute()

    await r.aclose()
    return job_id


async def get_job_status(
    job_id: str, redis_url: str = "redis://redis:6379"
) -> Optional[Dict[str, Any]]:
    r = redis.from_url(redis_url)
    job_key = f"{BULL_JOB_PREFIX}:{QUEUE_NAME}:{job_id}"
    job_data = await r.hgetall(job_key)
    await r.aclose()

    if not job_data:
        return None

    return {
        "id": job_data.get("id"),
        "status": (
            "completed"
            if job_data.get("finishedOn") != "0"
            else "processing"
            if job_data.get("processedOn") != "0"
            else "waiting"
        ),
        "attemptsMade": int(job_data.get("attemptsMade", 0)),
        "failedReason": job_data.get("failedReason") or None,
    }
