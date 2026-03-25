"""
Cost Tracker - Monitoramento de custos LLM.
Redis counters + endpoints auxiliares para dashboard em tempo real.
"""

from datetime import date, timedelta
from typing import Any, Dict

import redis.asyncio as aioredis
from fastapi import APIRouter

router = APIRouter(prefix="/costs", tags=["costs-tracker"])

REDIS_URL = "redis://redis:6379"

PRICE_PER_MILLION = {
    "claude-haiku-3-5": {"input": 0.25, "output": 1.25},
    "claude-sonnet-4-5": {"input": 3.00, "output": 15.00},
    "claude-opus-4-6": {"input": 15.00, "output": 75.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 2.50, "output": 10.00},
    "qwen2.5:7b": {"input": 0.0, "output": 0.0},
}


class CostTracker:
    def __init__(self, redis_url: str = REDIS_URL):
        self.redis_url = redis_url

    async def record_usage(
        self,
        model: str,
        input_tokens: int,
        output_tokens: int,
        skill: str = "",
        job_id: str = "",
    ) -> float:
        r = aioredis.from_url(self.redis_url)
        today = date.today().isoformat()
        month = today[:7]
        prices = PRICE_PER_MILLION.get(model, {"input": 0, "output": 0})
        cost = (
            (input_tokens * prices["input"]) + (output_tokens * prices["output"])
        ) / 1_000_000

        async with r.pipeline() as pipe:
            pipe.hincrbyfloat(f"costs:daily:{today}", model, cost)
            pipe.hincrby(f"tokens:daily:{today}", f"{model}:input", input_tokens)
            pipe.hincrby(f"tokens:daily:{today}", f"{model}:output", output_tokens)
            pipe.hincrbyfloat(f"costs:monthly:{month}", model, cost)
            pipe.hincrby(f"tokens:monthly:{month}", f"{model}:input", input_tokens)
            pipe.hincrby(f"tokens:monthly:{month}", f"{model}:output", output_tokens)
            if skill:
                pipe.hincrbyfloat(f"costs:skill:{today}", skill, cost)
            if job_id:
                pipe.hincrbyfloat(f"costs:job:{job_id}", "total", cost)
            pipe.expire(f"costs:daily:{today}", 90 * 86400)
            pipe.expire(f"tokens:daily:{today}", 90 * 86400)
            pipe.expire(f"costs:monthly:{month}", 400 * 86400)
            await pipe.execute()

        await r.aclose()
        return cost


@router.get("/dashboard")
async def get_costs_dashboard() -> Dict[str, Any]:
    r = aioredis.from_url(REDIS_URL)
    today = date.today().isoformat()
    month = today[:7]
    daily = await r.hgetall(f"costs:daily:{today}")
    monthly = await r.hgetall(f"costs:monthly:{month}")
    skills = await r.hgetall(f"costs:skill:{today}")

    last_7_days = []
    for i in range(7):
        d = (date.today() - timedelta(days=i)).isoformat()
        day_costs = await r.hgetall(f"costs:daily:{d}")
        total = sum(float(v) for v in day_costs.values()) if day_costs else 0
        last_7_days.append({"date": d, "total": round(total, 4)})

    skills_sorted = sorted(
        ((k, float(v)) for k, v in skills.items()), key=lambda x: x[1], reverse=True
    )[:5]
    await r.aclose()

    return {
        "today": {
            "by_model": {k: round(float(v), 4) for k, v in daily.items()}
            if daily
            else {},
            "total": round(sum(float(v) for v in daily.values()), 4) if daily else 0,
        },
        "this_month": {
            "by_model": {k: round(float(v), 4) for k, v in monthly.items()}
            if monthly
            else {},
            "total": round(sum(float(v) for v in monthly.values()), 4)
            if monthly
            else 0,
        },
        "by_skill_today": [{"skill": k, "cost": round(v, 4)} for k, v in skills_sorted],
        "last_7_days": last_7_days,
        "timestamp": today,
    }
