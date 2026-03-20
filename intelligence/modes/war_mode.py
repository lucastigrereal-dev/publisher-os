"""
Modo Guerra — quando detecta trending topic, produz pra TODAS as páginas.
Dispara 6 crews em paralelo (1 por página). Prioridade alta na fila.
"""
import logging
import json
import redis
import uuid
from datetime import datetime
from typing import Optional

logger = logging.getLogger("war_mode")
r = redis.Redis(host="redis", port=6379, decode_responses=True)

PAGES = [
    "afamiliatigrereal", "lucastigrereal", "oquecomeremnatal",
    "ondeirolimpia", "oinatalrn", "agenteviajabrasil"
]

FORMAT_MAP = {
    "afamiliatigrereal": "carrossel",
    "lucastigrereal": "reel",
    "oquecomeremnatal": "carrossel",
    "ondeirolimpia": "reel",
    "oinatalrn": "carrossel",
    "agenteviajabrasil": "multi_copy",
}


def activate_war_mode(topic: str, pages: list = None, reason: str = "manual") -> dict:
    """Dispara produção em massa pra todas as páginas."""
    if pages is None:
        pages = PAGES

    war_id = f"war-{str(uuid.uuid4())[:8]}"
    timestamp = datetime.utcnow().isoformat()

    logger.info(f"[WAR MODE] ATIVADO: '{topic}' para {len(pages)} páginas. Razão: {reason}")

    try:
        from intelligence.gamification.xp_system import award_xp
        award_xp("war_mode_activated")
    except Exception:
        pass

    r.hset(f"war:{war_id}", mapping={
        "status": "active",
        "topic": topic,
        "reason": reason,
        "pages": json.dumps(pages),
        "started_at": timestamp,
        "jobs_launched": "0",
    })

    jobs = []
    for page in pages:
        try:
            import httpx
            fmt = FORMAT_MAP.get(page, "carrossel")
            resp = httpx.post("http://localhost:8000/api/v1/crews/run", json={
                "crew_type": "content_production",
                "topic": f"{topic} - adaptado para @{page}",
                "page": page,
                "format_type": fmt,
            }, timeout=10)
            data = resp.json()
            jobs.append({"page": page, "format": fmt, "job_id": data.get("job_id"), "status": "launched"})
        except Exception as e:
            jobs.append({"page": page, "status": f"failed: {str(e)}"})

    r.hset(f"war:{war_id}", mapping={
        "jobs_launched": str(len([j for j in jobs if j.get("status") == "launched"])),
        "jobs": json.dumps(jobs, ensure_ascii=False),
    })

    logger.info(f"[WAR MODE] {len(jobs)} jobs disparados")
    return {"war_id": war_id, "topic": topic, "jobs": jobs, "total_pages": len(pages)}


def check_war_status(war_id: str) -> dict:
    """Verifica status de um modo guerra."""
    data = r.hgetall(f"war:{war_id}")
    if not data:
        return {"error": "War mode not found"}
    if "jobs" in data:
        data["jobs"] = json.loads(data["jobs"])
    if "pages" in data:
        data["pages"] = json.loads(data["pages"])
    return data


def auto_detect_war_trigger(trend_score: float = 80) -> Optional[str]:
    """Verifica se algum trend merece modo guerra (chamado pelo n8n)."""
    try:
        from intelligence.tools.all_tools import discover_trends
        trends = discover_trends.run("viagem família brasil nordeste")
        if isinstance(trends, str):
            data = json.loads(trends)
        else:
            data = trends

        if isinstance(data, dict):
            for topic, score in data.items():
                if isinstance(score, (int, float)) and score >= trend_score:
                    return topic
        return None
    except Exception:
        return None
