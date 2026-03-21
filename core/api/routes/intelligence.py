"""Publisher OS — Intelligence routes: trends, repurpose, brand guard, thumbnail, caption, schedule, weekly-wrap, webhook, suggestions."""

import logging
import uuid
import json
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Query
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["intelligence"])


# ---------- GET /api/trends ----------
@router.get("/trends")
@router.get("/trends/")
async def get_trends():
    """Detecta tendências em alta no nicho viagem/família/brasil."""
    from skills.strategy.trend_alert import TrendAlert
    ta = TrendAlert()
    return ta.run()


# ---------- GET /api/repurpose/suggestions ----------
@router.get("/repurpose/suggestions")
@router.get("/repurpose/suggestions/")
async def get_repurpose_suggestions():
    """Lista outputs que nunca foram reutilizados em outros formatos."""
    from skills.strategy.repurpose_detector import RepurposeDetector
    rd = RepurposeDetector()
    return rd.run()


# ---------- POST /api/guard/check ----------
class GuardRequest(BaseModel):
    text: str
    type: str = "caption"


@router.post("/guard/check")
@router.post("/guard/check/")
async def guard_check(req: GuardRequest):
    """Verifica tom e identidade de marca no conteudo."""
    from skills.quality.brand_guard import BrandGuard
    bg = BrandGuard()
    return bg.check(req.text, req.type)


# ---------- GET /api/suggestions ----------
@router.get("/suggestions")
@router.get("/suggestions/")
async def get_suggestions(q: str = Query(default="", min_length=0)):
    """Retorna sugestões de comandos baseadas no texto digitado (AI-powered)."""
    if not q or len(q.strip()) < 2:
        return {"suggestions": [
            "cria 5 reels sobre viagem de familia",
            "cria carrossel sobre Natal RN",
            "reposta https://instagram.com/p/...",
            "cria shorts do youtube https://...",
            "cria roteiro faceless sobre Olimpia",
        ]}

    import os
    from litellm import completion

    PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
    PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

    try:
        resp = completion(
            model="openai/cloud-cheap",
            api_base=PROXY_BASE,
            api_key=PROXY_KEY,
            messages=[
                {"role": "system", "content": "Voce e o JARVIS. Sugira 4 comandos de criacao de conteudo completando o que o usuario digitou. Contexto: paginas de viagem/familia brasileira com 690K seguidores no Instagram, YouTube, TikTok. Retorne SOMENTE um array JSON com 4 strings, ex: [\"...\", \"...\", \"...\", \"...\"]"},
                {"role": "user", "content": f"Usuario digitou: {q[:100]}"},
            ],
            max_tokens=200,
        )
        raw = resp.choices[0].message.content.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        suggestions = json.loads(raw)
        if isinstance(suggestions, list):
            return {"suggestions": [str(s) for s in suggestions[:5]]}
    except Exception as e:
        logger.warning(f"suggestions LLM: {e}")

    # Fallback: filtro simples por palavras-chave
    all_suggestions = [
        f"cria 5 reels sobre {q}",
        f"cria carrossel sobre {q}",
        f"cria roteiro faceless sobre {q}",
        f"cria shorts do youtube sobre {q}",
    ]
    return {"suggestions": all_suggestions}


# ---------- POST /api/thumbnail ----------
class ThumbnailRequest(BaseModel):
    title: str
    subtitle: str = ""
    color: str = ""


@router.post("/thumbnail")
@router.post("/thumbnail/")
async def generate_thumbnail(req: ThumbnailRequest):
    """Gera thumbnail PNG 1280x720 via html2image."""
    from skills.image.thumbnail_generator import ThumbnailGenerator
    tg = ThumbnailGenerator()
    return tg.generate(req.title, req.subtitle, req.color)


# ---------- POST /api/optimize/caption ----------
class CaptionRequest(BaseModel):
    text: str
    platform: str = "instagram"


@router.post("/optimize/caption")
@router.post("/optimize/caption/")
async def optimize_caption(req: CaptionRequest):
    """Otimiza legenda baseado em padrões de sucesso da plataforma."""
    from skills.content.caption_optimizer import CaptionOptimizer
    co = CaptionOptimizer()
    return co.optimize(req.text, req.platform)


# ---------- GET /api/schedule/best ----------
@router.get("/schedule/best")
@router.get("/schedule/best/")
async def get_best_schedule(platform: str = Query(default="instagram")):
    """Retorna melhor horário de publicação para a plataforma."""
    from skills.strategy.smart_scheduler import SmartScheduler
    ss = SmartScheduler()
    return ss.best_time(platform)


# ---------- GET /api/weekly-wrap ----------
@router.get("/weekly-wrap")
@router.get("/weekly-wrap/")
async def get_weekly_wrap():
    """Gera resumo semanal de produção com stats e brief Qwen."""
    from skills.strategy.weekly_wrap import WeeklyWrap
    ww = WeeklyWrap()
    return ww.generate()


# ---------- POST /api/webhook/incoming ----------
class WebhookPayload(BaseModel):
    type: str = "repost"
    url: Optional[str] = None
    topic: Optional[str] = None
    platform: Optional[str] = None
    source: Optional[str] = "webhook"


@router.post("/webhook/incoming")
@router.post("/webhook/incoming/")
async def incoming_webhook(payload: WebhookPayload):
    """Recebe webhooks externos e cria jobs automaticamente."""
    import os
    import redis as redis_lib

    REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")

    job_id = str(uuid.uuid4())[:8]
    now = datetime.utcnow().isoformat()

    job = {
        "id": job_id,
        "type": payload.type,
        "topic": payload.topic or payload.url or f"webhook-{payload.source}",
        "input_url": payload.url or "",
        "platform": payload.platform or "instagram",
        "status": "pending",
        "created_at": now,
        "source": f"webhook:{payload.source}",
        "num_outputs": 1,
        "quality_mode": "LOW_COST",
        "estimated_cost": 0.001,
    }

    try:
        r = redis_lib.from_url(REDIS_URL, decode_responses=True)
        job_json = json.dumps(job, default=str)
        r.rpush("publisher:jobs", job_json)
        r.hset(f"publisher:job:{job_id}", mapping={
            "payload": job_json,
            "status": "pending",
            "created_at": now,
        })
        logger.info(f"Webhook job criado: {job_id} ({payload.type})")
    except Exception as e:
        logger.error(f"Webhook Redis error: {e}")
        return {"ok": False, "error": str(e)}

    return {"ok": True, "job_id": job_id, "type": payload.type, "status": "pending"}


# ---------- GET /api/competitors ----------
MOCK_COMPETITORS = [
    {"username": "viajandocomfilhos", "platform": "instagram", "followers": 250000, "est_engagement": 3.8},
    {"username": "familiabrasileira", "platform": "instagram", "followers": 180000, "est_engagement": 4.2},
    {"username": "destinoscomkids", "platform": "instagram", "followers": 95000, "est_engagement": 5.1},
    {"username": "roteirobrasil", "platform": "instagram", "followers": 320000, "est_engagement": 3.2},
    {"username": "viagemfamiliabr", "platform": "instagram", "followers": 150000, "est_engagement": 4.7},
]


@router.get("/competitors")
@router.get("/competitors/")
async def get_competitors():
    """Lista competidores monitorados."""
    try:
        from core.db import query
        # Ensure table and seed mock data
        query("""CREATE TABLE IF NOT EXISTS competitors (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            username TEXT NOT NULL,
            platform TEXT NOT NULL,
            followers INT DEFAULT 0,
            est_engagement FLOAT DEFAULT 0,
            created_at TIMESTAMPTZ DEFAULT now()
        )""")
        # Seed mock if empty
        count = query("SELECT COUNT(*) as cnt FROM competitors")
        if count and int(count[0].get("cnt") or 0) == 0:
            for c in MOCK_COMPETITORS:
                try:
                    query(
                        """INSERT INTO competitors (username, platform, followers, est_engagement)
                           VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING""",
                        (c["username"], c["platform"], c["followers"], c["est_engagement"])
                    )
                except Exception:
                    pass
        rows = query("SELECT id::text, username, platform, followers, est_engagement FROM competitors ORDER BY followers DESC")
        if rows:
            return {"competitors": [dict(r) for r in rows], "source": "supabase"}
    except Exception as e:
        logger.warning(f"competitors DB: {e}")
    return {"competitors": MOCK_COMPETITORS, "source": "mock"}


# ---------- GET /api/asset-versions/:output_id ----------
@router.get("/asset-versions/{output_id}")
async def get_asset_versions(output_id: str):
    """Retorna versões de um output."""
    try:
        from core.db import query
        query("""CREATE TABLE IF NOT EXISTS asset_versions (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            output_id UUID,
            version INT DEFAULT 1,
            file_path TEXT,
            changes TEXT,
            created_at TIMESTAMPTZ DEFAULT now()
        )""")
        rows = query(
            "SELECT id::text, output_id::text, version, file_path, changes, created_at::text FROM asset_versions WHERE output_id=%s::uuid ORDER BY version DESC",
            (output_id,)
        )
        return {"versions": [dict(r) for r in (rows or [])], "total": len(rows or [])}
    except Exception as e:
        logger.warning(f"asset-versions: {e}")
        return {"versions": [], "total": 0}


# ---------- POST /api/jobs/:job_id/depends-on ----------
class DependsOnRequest(BaseModel):
    depends_on: list


@router.post("/jobs/{job_id}/depends-on")
async def set_depends_on(job_id: str, req: DependsOnRequest):
    """Define dependências de um job."""
    try:
        from core.db import query
        # Ensure column exists
        query("ALTER TABLE jobs ADD COLUMN IF NOT EXISTS depends_on JSONB DEFAULT '[]'")
        query(
            "UPDATE jobs SET depends_on=%s WHERE id=%s::uuid",
            (json.dumps(req.depends_on), job_id)
        )
        return {"ok": True, "job_id": job_id, "depends_on": req.depends_on}
    except Exception as e:
        return {"ok": False, "error": str(e)}
