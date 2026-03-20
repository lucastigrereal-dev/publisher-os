"""Publisher OS — Rotas /api/jobs (lê do Redis real)."""

import os
import json
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query

import redis

logger = logging.getLogger("publisher-os-jobs")

router = APIRouter(prefix="/api/jobs", tags=["jobs"])

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")
_redis = None


def get_redis():
    global _redis
    if _redis is None:
        _redis = redis.from_url(REDIS_URL, decode_responses=True)
    return _redis


def _jobs_from_supabase() -> list:
    from core.db import query
    rows = query(
        """SELECT id::text, type, topic, status, quality_mode, platforms,
                  estimated_cost, actual_cost, created_at::text, started_at::text,
                  finished_at::text, error
           FROM jobs ORDER BY created_at DESC LIMIT 50"""
    )
    if not rows:
        return []
    return [
        {
            "job_id": r["id"],
            "type": r["type"],
            "topic": r.get("topic") or "",
            "status": r["status"],
            "quality_mode": r.get("quality_mode") or "BALANCED",
            "platforms": r.get("platforms") or [],
            "estimated_cost": float(r.get("estimated_cost") or 0),
            "actual_cost": float(r.get("actual_cost") or 0),
            "created_at": r.get("created_at") or "",
            "finished_at": r.get("finished_at") or "",
            "error": r.get("error") or "",
            "source": "supabase",
        }
        for r in rows
    ]


def _jobs_from_redis() -> tuple:
    r = get_redis()
    queued = r.lrange("publisher:jobs", 0, -1)
    job_keys = r.keys("publisher:job:*")
    jobs = []
    for key in sorted(job_keys):
        data = r.hgetall(key)
        try:
            payload = json.loads(data.get("payload", "{}"))
            jobs.append({
                "job_id": payload.get("id", key.split(":")[-1]),
                "type": payload.get("type", "unknown"),
                "topic": payload.get("topic", ""),
                "num_outputs": payload.get("num_outputs", 1),
                "quality_mode": payload.get("quality_mode", "BALANCED"),
                "status": data.get("status", payload.get("status", "unknown")),
                "created_at": data.get("created_at", payload.get("created_at", "")),
                "estimated_cost": payload.get("estimated_cost", 0),
                "platforms": payload.get("platforms", []),
                "source": "redis",
            })
        except Exception:
            jobs.append({"job_id": key, "status": "parse_error", "source": "redis"})
    return jobs, len(queued)


@router.get("")
@router.get("/")
async def list_jobs(search: Optional[str] = Query(default=None)):
    """Lista jobs — Supabase primeiro, Redis como fallback. Aceita ?search=."""
    queue_depth = 0
    try:
        jobs = _jobs_from_supabase()
        try:
            queue_depth = get_redis().llen("publisher:jobs")
        except Exception:
            pass
        if search:
            q = search.lower()
            jobs = [j for j in jobs if q in (j.get("topic") or "").lower() or q in (j.get("type") or "").lower()]
        return {"jobs": jobs, "total": len(jobs), "queue_depth": queue_depth, "source": "supabase"}
    except Exception as e:
        logger.warning(f"Supabase jobs fallback to Redis: {e}")
        jobs, queue_depth = _jobs_from_redis()
        if search:
            q = search.lower()
            jobs = [j for j in jobs if q in (j.get("topic") or "").lower() or q in (j.get("type") or "").lower()]
        return {"jobs": jobs, "total": len(jobs), "queue_depth": queue_depth, "source": "redis"}


@router.get("/{job_id}")
async def get_job(job_id: str):
    """Retorna detalhes de um job pelo ID."""
    r = get_redis()
    data = r.hgetall(f"publisher:job:{job_id}")
    if not data:
        raise HTTPException(status_code=404, detail=f"Job {job_id} nao encontrado")

    try:
        payload = json.loads(data.get("payload", "{}"))
    except Exception:
        payload = {}

    return {
        "job_id": job_id,
        "status": data.get("status", "unknown"),
        "created_at": data.get("created_at", ""),
        "payload": payload,
    }


@router.delete("/{job_id}")
async def cancel_job(job_id: str):
    """Cancela um job pendente."""
    r = get_redis()
    key = f"publisher:job:{job_id}"
    if not r.exists(key):
        raise HTTPException(status_code=404, detail=f"Job {job_id} nao encontrado")

    r.hset(key, "status", "cancelled")

    # Remove da fila se ainda estiver la
    queued = r.lrange("publisher:jobs", 0, -1)
    for item in queued:
        try:
            p = json.loads(item)
            if p.get("id") == job_id:
                r.lrem("publisher:jobs", 1, item)
                break
        except Exception:
            pass

    return {"ok": True, "job_id": job_id, "status": "cancelled"}


@router.post("/{job_id}/duplicate")
async def duplicate_job(job_id: str):
    """Duplica um job existente como novo job pending."""
    r = get_redis()
    data = r.hgetall(f"publisher:job:{job_id}")
    if not data:
        raise HTTPException(status_code=404, detail=f"Job {job_id} nao encontrado")

    try:
        old_payload = json.loads(data.get("payload", "{}"))
    except Exception:
        raise HTTPException(status_code=500, detail="Payload invalido")

    import uuid
    from datetime import datetime
    new_id = str(uuid.uuid4())[:8]
    old_payload["id"] = new_id
    old_payload["status"] = "pending"
    old_payload["created_at"] = datetime.utcnow().isoformat()
    old_payload["outputs"] = []
    old_payload["error"] = None

    new_json = json.dumps(old_payload, default=str)
    r.rpush("publisher:jobs", new_json)
    r.hset(f"publisher:job:{new_id}", mapping={
        "payload": new_json,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat(),
    })

    return {"ok": True, "job_id": new_id, "duplicated_from": job_id, "status": "pending"}


@router.get("/{job_id}/replay")
async def get_job_replay(job_id: str):
    """Retorna logs de replay do job — LRANGE publisher:job:{id}:log."""
    r = get_redis()
    raw_logs = r.lrange(f"publisher:job:{job_id}:log", 0, -1)

    logs = []
    for entry in raw_logs:
        try:
            parts = entry.split("|", 3)
            if len(parts) == 4:
                timestamp, agent, action, message = parts
                logs.append({
                    "timestamp": timestamp,
                    "agent": agent,
                    "action": action,
                    "message": message,
                })
        except Exception:
            pass

    return {"job_id": job_id, "logs": logs, "count": len(logs)}
