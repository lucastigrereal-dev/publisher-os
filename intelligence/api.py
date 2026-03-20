"""
Endpoints FastAPI para executar crews de agentes.
POST /api/v1/crews/run — dispara uma crew
GET  /api/v1/crews/{job_id}/status — verifica status
GET  /api/v1/crews/active — lista crews recentes
"""
from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from typing import Optional
import uuid
import json
import os
import logging

logger = logging.getLogger("intelligence_api")
router = APIRouter(prefix="/api/v1", tags=["Intelligence"])


def _get_redis():
    import redis
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        decode_responses=True
    )


class CrewRunRequest(BaseModel):
    crew_type: str = "content_production"
    topic: str
    page: str = "afamiliatigrereal"
    format_type: str = "carrossel"


def _run_crew_background(job_id: str, crew_type: str, topic: str, page: str, format_type: str):
    """Executa crew em background thread com state machine e XP."""
    r = _get_redis()

    # State machine — wrap em try/except pra não quebrar se falhar
    sm = None
    try:
        from core.state_machine.job_states import JobStateMachine
        sm = JobStateMachine(job_id)
        sm.enqueue()
        sm.start()
    except Exception as sm_err:
        logger.warning(f"State machine init failed (non-fatal): {sm_err}")

    try:
        r.hset(f"crew:{job_id}", mapping={
            "status": "running",
            "crew_type": crew_type,
            "topic": topic
        })

        if crew_type == "content_production":
            from intelligence.crews.content_crew import run_content_production
            result = run_content_production(topic=topic, page=page, format_type=format_type)
        else:
            result = {"error": f"Crew type '{crew_type}' não implementado"}

        # Avança state machine em sucesso
        try:
            if sm:
                sm.submit_review()
                sm.approve_review()
                sm.approve()
                sm.schedule()
        except Exception as sm_err:
            logger.warning(f"State machine transition failed (non-fatal): {sm_err}")

        # XP por crew completada
        try:
            from intelligence.gamification.xp_system import award_xp
            award_xp("crew_completed")
        except Exception:
            pass

        # Salva resultado na memória (feedback loop)
        try:
            from intelligence.memory.memory_service import remember
            remember(
                f"Crew completou: {topic} para {page}",
                "viral_patterns",
                {"page_id": page, "format": format_type}
            )
        except Exception:
            pass

        r.hset(f"crew:{job_id}", mapping={
            "status": "completed",
            "result": json.dumps(result, ensure_ascii=False, default=str)
        })
        r.expire(f"crew:{job_id}", 86400)  # TTL 24h
        logger.info(f"Crew {job_id} concluída com sucesso")

    except Exception as e:
        logger.error(f"Crew {job_id} falhou: {str(e)}")
        try:
            if sm:
                sm.fail()
        except Exception:
            pass
        r.hset(f"crew:{job_id}", mapping={
            "status": "failed",
            "error": str(e)
        })
        r.expire(f"crew:{job_id}", 86400)


@router.post("/crews/run")
async def run_crew(request: CrewRunRequest, background_tasks: BackgroundTasks):
    """Dispara execução de uma crew em background."""
    job_id = str(uuid.uuid4())[:8]
    r = _get_redis()

    r.hset(f"crew:{job_id}", mapping={
        "status": "queued",
        "crew_type": request.crew_type,
        "topic": request.topic,
        "page": request.page
    })
    r.expire(f"crew:{job_id}", 86400)

    background_tasks.add_task(
        _run_crew_background,
        job_id=job_id,
        crew_type=request.crew_type,
        topic=request.topic,
        page=request.page,
        format_type=request.format_type
    )

    return {
        "job_id": job_id,
        "status": "queued",
        "message": f"Crew '{request.crew_type}' iniciada para '{request.topic}'"
    }


@router.get("/crews/active")
async def list_active_crews():
    """Lista todas as crews ativas ou recentes."""
    r = _get_redis()
    keys = r.keys("crew:*")
    crews = []
    for key in keys[:20]:
        data = r.hgetall(key)
        data["job_id"] = key.replace("crew:", "")
        crews.append(data)
    return {"active_crews": crews, "total": len(crews)}


@router.get("/crews/{job_id}/status")
async def get_crew_status(job_id: str):
    """Verifica status de uma execução de crew."""
    r = _get_redis()
    data = r.hgetall(f"crew:{job_id}")
    if not data:
        raise HTTPException(status_code=404, detail=f"Job {job_id} não encontrado")
    return data
