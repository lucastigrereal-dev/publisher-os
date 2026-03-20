"""Publisher OS — SSE /events/jobs (Server-Sent Events para atualizacoes de jobs)."""

import os
import json
import asyncio
import logging
from fastapi import APIRouter
from sse_starlette.sse import EventSourceResponse

import redis

logger = logging.getLogger("publisher-os-events")

router = APIRouter(tags=["events"])

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")


@router.get("/events/jobs")
async def job_events():
    """SSE stream — envia updates quando jobs mudam de status."""
    async def event_generator():
        r = redis.from_url(REDIS_URL, decode_responses=True)
        pubsub = r.pubsub()
        pubsub.subscribe("publisher:events")

        # Enviar estado inicial
        keys = r.keys("publisher:job:*")
        yield {
            "event": "init",
            "data": json.dumps({"total_jobs": len(keys), "queue_depth": r.llen("publisher:jobs")}),
        }

        try:
            while True:
                msg = pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if msg and msg.get("type") == "message":
                    yield {"event": "job_update", "data": msg["data"]}
                else:
                    # Heartbeat a cada 5s
                    yield {"event": "ping", "data": json.dumps({"queue": r.llen("publisher:jobs")})}
                    await asyncio.sleep(5)
        except asyncio.CancelledError:
            pubsub.unsubscribe()
            pubsub.close()

    return EventSourceResponse(event_generator())
