"""Publisher OS — /api/costs, /api/system/status, /api/outputs, /api/mode."""

import os
import json
import shutil
import subprocess
import logging
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

import redis
import yaml

logger = logging.getLogger("publisher-os-system")

router = APIRouter(prefix="/api", tags=["system"])

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")


def _redis():
    return redis.from_url(REDIS_URL, decode_responses=True)


# ---------- GET /api/costs ----------
@router.get("/costs")
@router.get("/costs/")
async def get_costs():
    """Breakdown de custo por modelo — Supabase primeiro, Redis fallback."""
    # Supabase primary
    try:
        from core.db import query
        rows = query(
            """SELECT model, provider,
                      SUM(cost_usd)::float AS total_cost,
                      SUM(input_tokens) AS input_tokens,
                      SUM(output_tokens) AS output_tokens,
                      COUNT(*) AS calls
               FROM llm_costs GROUP BY model, provider ORDER BY total_cost DESC"""
        )
        total = sum(float(r.get("total_cost") or 0) for r in (rows or []))
        return {
            "total_cost_usd": round(total, 6),
            "by_model": [dict(r) for r in (rows or [])],
            "source": "supabase",
            "note": "LOW_COST mode = custo zero (100% local Ollama)",
        }
    except Exception as e:
        logger.warning(f"costs supabase fallback: {e}")

    # Redis fallback
    r = _redis()
    keys = r.keys("publisher:job:*")
    total = 0.0
    by_type = {}
    for k in keys:
        data = r.hgetall(k)
        try:
            p = json.loads(data.get("payload", "{}"))
            cost = float(p.get("actual_cost") or p.get("estimated_cost") or 0)
            total += cost
            jt = p.get("type", "unknown")
            by_type[jt] = by_type.get(jt, 0) + cost
        except Exception:
            pass
    return {
        "total_cost_usd": round(total, 4),
        "by_type": by_type,
        "jobs_counted": len(keys),
        "source": "redis",
        "note": "LOW_COST mode = custo zero (100% local Ollama)",
    }


# ---------- GET /api/system/status ----------
@router.get("/system/status")
@router.get("/system/status/")
async def system_status():
    """Status do sistema: containers + recursos."""
    # CPU / RAM do host
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=0.5)
        mem = psutil.virtual_memory()
        ram = {"total_gb": round(mem.total / 1e9, 1), "used_pct": mem.percent}
    except Exception:
        cpu = -1
        ram = {"total_gb": -1, "used_pct": -1}

    # Containers via docker CLI
    containers = []
    try:
        out = subprocess.check_output(
            ["docker", "ps", "--format", "{{.Names}}|{{.Status}}|{{.Ports}}"],
            text=True, timeout=5
        )
        for line in out.strip().split("\n"):
            if line and "publisher-os" in line or "open-webui" in line:
                parts = line.split("|")
                containers.append({
                    "name": parts[0] if parts else "",
                    "status": parts[1] if len(parts) > 1 else "",
                    "ports": parts[2] if len(parts) > 2 else "",
                })
    except Exception:
        # Dentro do container nao temos docker CLI, listar servicos conhecidos
        import socket
        services = [
            ("ollama", "ollama", 11434),
            ("litellm", "litellm", 4000),
            ("redis", "redis", 6379),
            ("supabase-db", "supabase-db", 5432),
            ("n8n", "n8n", 5678),
            ("minio", "minio", 9000),
        ]
        for name, host, port in services:
            try:
                s = socket.create_connection((host, port), timeout=2)
                s.close()
                containers.append({"name": name, "status": "up", "port": port})
            except Exception:
                containers.append({"name": name, "status": "down", "port": port})

    # Redis info
    try:
        r = _redis()
        queue_depth = r.llen("publisher:jobs")
        total_jobs = len(r.keys("publisher:job:*"))
    except Exception:
        queue_depth = -1
        total_jobs = -1

    # GPU via nvidia-smi no container ollama
    gpu = {"utilization_pct": 0, "memory_used_mb": 0, "memory_total_mb": 0}
    try:
        out = subprocess.check_output(
            ["docker", "exec", "publisher-os-ollama-1", "nvidia-smi",
             "--query-gpu=utilization.gpu,memory.used,memory.total",
             "--format=csv,noheader,nounits"],
            text=True, timeout=5
        ).strip()
        parts = [p.strip() for p in out.split(",")]
        if len(parts) >= 3:
            gpu = {
                "utilization_pct": float(parts[0]),
                "memory_used_mb": float(parts[1]),
                "memory_total_mb": float(parts[2]),
            }
    except Exception:
        pass

    # Disk
    try:
        disk = shutil.disk_usage("/")
        disk_info = {
            "total_gb": round(disk.total / 1e9, 1),
            "used_gb": round(disk.used / 1e9, 1),
            "used_pct": round(disk.used / disk.total * 100, 1),
        }
    except Exception:
        disk_info = {"total_gb": 0, "used_gb": 0, "used_pct": 0}

    return {
        "cpu_pct": cpu,
        "ram": ram,
        "gpu": gpu,
        "disk": disk_info,
        "services": containers,
        "redis": {"queue_depth": queue_depth, "total_jobs": total_jobs},
    }


# ---------- GET /api/outputs ----------
@router.get("/outputs")
@router.get("/outputs/")
async def list_outputs(search: Optional[str] = Query(default=None)):
    """Lista outputs — Supabase primeiro, filesystem fallback. Aceita ?search=."""
    try:
        from core.db import query
        rows = query(
            """SELECT id::text, job_id::text, type, platform, file_path,
                      file_size, thumbnail_path, created_at::text
               FROM outputs ORDER BY created_at DESC LIMIT 50"""
        )
        if rows is not None:
            files = [dict(r) for r in rows]
            if search:
                q = search.lower()
                files = [f for f in files if q in (f.get("file_path") or "").lower() or q in (f.get("type") or "").lower()]
            return {"files": files, "total": len(files), "source": "supabase"}
    except Exception as e:
        logger.warning(f"outputs supabase fallback: {e}")

    # Filesystem fallback
    base = Path("/app/storage/outputs")
    files = []
    if base.exists():
        for f in sorted(base.rglob("*"), key=lambda x: x.stat().st_mtime, reverse=True):
            if f.is_file() and not f.name.startswith(".") and f.name != "__init__.py":
                files.append({
                    "file_path": str(f.relative_to(base)),
                    "file_size": f.stat().st_size,
                    "type": f.suffix.lstrip("."),
                    "source": "filesystem",
                })
    return {"files": files[:50], "total": len(files), "source": "filesystem"}


# ---------- GET /api/analytics ----------
@router.get("/analytics")
@router.get("/analytics/")
async def get_analytics():
    """Metricas de performance por plataforma — content_metrics."""
    try:
        from core.db import query
        rows = query(
            """SELECT platform,
                      COUNT(*) AS posts,
                      SUM(views) AS total_views,
                      SUM(likes) AS total_likes,
                      SUM(comments) AS total_comments,
                      SUM(shares) AS total_shares,
                      ROUND(AVG(engagement_rate)::numeric, 2) AS avg_engagement_rate,
                      MAX(measured_at)::text AS last_measured
               FROM content_metrics GROUP BY platform ORDER BY total_views DESC"""
        )
        totals = query(
            """SELECT SUM(views) AS views, SUM(likes) AS likes,
                      SUM(comments) AS comments, SUM(shares) AS shares,
                      COUNT(*) AS posts FROM content_metrics"""
        )
        t = totals[0] if totals else {}
        return {
            "by_platform": [dict(r) for r in (rows or [])],
            "totals": {
                "views": int(t.get("views") or 0),
                "likes": int(t.get("likes") or 0),
                "comments": int(t.get("comments") or 0),
                "shares": int(t.get("shares") or 0),
                "posts": int(t.get("posts") or 0),
            },
            "source": "supabase",
        }
    except Exception as e:
        logger.warning(f"analytics error: {e}")
        return {
            "by_platform": [],
            "totals": {"views": 0, "likes": 0, "comments": 0, "shares": 0, "posts": 0},
            "source": "empty",
            "note": "Nenhuma metrica coletada ainda. Use a skill de analytics para importar dados.",
        }


# ---------- GET /api/pages ----------
DEFAULT_PAGES = [
    {"name": "O Que Comer em Natal", "handle": "oquecomeremnatal", "niche": "gastronomia / natal rn", "followers": 120000, "avg_views": 8000, "avg_engagement": 4.2, "posts_week": 5, "status": "active"},
    {"name": "Onde ir em Olímpia", "handle": "ondeirolimpia", "niche": "turismo / olímpia sp", "followers": 95000, "avg_views": 6500, "avg_engagement": 3.8, "posts_week": 4, "status": "active"},
    {"name": "Lucas Tigre", "handle": "lucastigrereal", "niche": "lifestyle / pessoal", "followers": 180000, "avg_views": 12000, "avg_engagement": 5.1, "posts_week": 7, "status": "active"},
    {"name": "A Família Tigre", "handle": "afamiliatigrereal", "niche": "familia / viagem", "followers": 210000, "avg_views": 15000, "avg_engagement": 6.3, "posts_week": 6, "status": "active"},
    {"name": "O Natal RN", "handle": "oinatalrn", "niche": "turismo / natal rn", "followers": 55000, "avg_views": 3500, "avg_engagement": 3.2, "posts_week": 4, "status": "active"},
    {"name": "A Gente Viaja Brasil", "handle": "agenteviajabrasil", "niche": "viagem / brasil", "followers": 30000, "avg_views": 2000, "avg_engagement": 2.9, "posts_week": 3, "status": "review"},
]


@router.get("/pages")
@router.get("/pages/")
async def get_pages():
    """Lista paginas Instagram — Supabase primeiro, defaults fallback."""
    try:
        from core.db import query
        rows = query(
            """SELECT id::text, page_name AS name, handle, niche, followers, avg_views,
                      avg_engagement, posts_week, status
               FROM instagram_pages ORDER BY followers DESC"""
        )
        if rows and len(rows) > 0:
            return {"pages": [dict(r) for r in rows], "total": len(rows), "source": "supabase"}

        # Tabela vazia — insere os defaults
        for p in DEFAULT_PAGES:
            try:
                query(
                    """INSERT INTO instagram_pages (page_name, username, handle, niche, followers, avg_views, avg_engagement, posts_week, status)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (handle) DO NOTHING""",
                    (p["name"], p["handle"], p["handle"], p["niche"], p["followers"],
                     p["avg_views"], p["avg_engagement"], p["posts_week"], p["status"])
                )
            except Exception:
                pass
        rows2 = query(
            """SELECT id::text, page_name AS name, handle, niche, followers, avg_views,
                      avg_engagement, posts_week, status
               FROM instagram_pages ORDER BY followers DESC"""
        )
        return {"pages": [dict(r) for r in (rows2 or [])], "total": len(rows2 or []), "source": "supabase"}
    except Exception as e:
        logger.warning(f"pages supabase fallback: {e}")
        # Retorna defaults sem salvar no DB
        defaults = [{"id": str(i), **p} for i, p in enumerate(DEFAULT_PAGES)]
        return {"pages": defaults, "total": len(defaults), "source": "defaults"}


# ---------- POST /api/mode ----------
MODELS_YAML = Path("/app/config/models.yaml")
VALID_MODES = {"LOW_COST", "BALANCED", "PREMIUM"}


class ModeRequest(BaseModel):
    mode: str


@router.get("/mode")
@router.get("/mode/")
async def get_mode():
    """Retorna o modo ativo."""
    try:
        with open(MODELS_YAML, "r") as f:
            cfg = yaml.safe_load(f) or {}
        return {"active_mode": cfg.get("active_mode", "LOW_COST")}
    except Exception as e:
        return {"active_mode": "LOW_COST", "error": str(e)}


@router.post("/mode")
@router.post("/mode/")
async def set_mode(req: ModeRequest):
    """Altera o quality mode ativo."""
    mode = req.mode.upper()
    if mode not in VALID_MODES:
        raise HTTPException(status_code=400, detail=f"Modo invalido. Use: {VALID_MODES}")

    try:
        with open(MODELS_YAML, "r") as f:
            cfg = yaml.safe_load(f) or {}

        cfg["active_mode"] = mode

        with open(MODELS_YAML, "w") as f:
            yaml.dump(cfg, f, default_flow_style=False, allow_unicode=True)

        return {"active_mode": mode}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ---------- GET /api/models ----------
@router.get("/models")
@router.get("/models/")
async def get_models():
    """Lista todos os modelos configurados no LiteLLM gateway."""
    from core.policy_engine import list_available_models
    return {"models": list_available_models()}


@router.get("/models/recommend")
@router.get("/models/recommend/")
async def recommend_model(
    skill: Optional[str] = Query(default=None),
    task: Optional[str] = Query(default=None),
    mode: str = Query(default="BALANCED"),
):
    """Retorna modelo recomendado. Ex: ?skill=hook_generator&mode=BALANCED"""
    from core.policy_engine import choose_model
    result = choose_model(skill_name=skill, task_type=task, mode=mode.upper())
    return result


# ---------- GET /api/v2/models ----------
@router.get("/v2/models")
@router.get("/v2/models/")
async def list_models_v2():
    """Lista modelos com budget diário e gasto atual (Policy Engine v2)."""
    from core.policy_engine_v2 import MODELS, get_daily_spend
    daily = get_daily_spend()
    return {
        "models": [
            {
                "name": m.name,
                "model_id": m.model_id,
                "cost_per_1k": m.cost_per_1k,
                "daily_limit": m.max_daily_usd,
                "daily_spent": daily.get(m.name, 0),
                "budget_remaining": max(0, m.max_daily_usd - daily.get(m.name, 0)) if m.max_daily_usd > 0 else None
            }
            for m in MODELS
        ],
        "total_daily_spend": sum(daily.values())
    }


@router.get("/v2/models/recommend")
@router.get("/v2/models/recommend/")
async def recommend_model_v2(
    skill: str = Query(default="caption_writer"),
    mode: str = Query(default="BALANCED"),
):
    """Retorna recomendação com budget check. Ex: ?skill=creative_director"""
    from core.policy_engine_v2 import get_model_recommendation
    return get_model_recommendation(skill, mode)
