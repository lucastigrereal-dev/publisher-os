"""Publisher OS — API Gateway."""

from contextlib import asynccontextmanager
import logging
import os
from datetime import datetime
from urllib.parse import urlencode
import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.api.routes.command import router as command_router
from core.api.routes.jobs import router as jobs_router
from core.api.routes.skills import router as skills_router
from core.api.routes.system import router as system_router
from core.api.routes.events import router as events_router
from core.api.routes.briefing import router as briefing_router
from core.api.routes.intelligence import router as intelligence_router
from core.cost_tracker import router as cost_tracker_router
from core.api.routes.creative import router as creative_router
from core.api.routes.pm import router as pm_router
from core.api.routes.assistant import router as assistant_router
from core.api.routes.effects import router as effects_router
from core.api.routes.ads import router as ads_router
from core.api.routes.seo import router as seo_router
from core.api.routes.comments import router as comments_router
from core.api.routes.audio import router as audio_router
from intelligence.api import router as crews_router
from intelligence.triggers import router as triggers_router
from intelligence.flows.api import router as flows_router
from intelligence.graph.api import router as graph_router
from api.middleware.rate_limit import setup_rate_limiting
from core.health.credential_watcher import CredentialWatcher

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


@asynccontextmanager
async def lifespan_manager(app: FastAPI):
    scheduler = None
    try:
        from core.scheduler.crew_scheduler import init_scheduler

        scheduler = init_scheduler()
        logging.getLogger(__name__).info("PublisherScheduler iniciado")
    except Exception as exc:
        logging.getLogger(__name__).warning("Scheduler nao iniciado: %s", exc)

    yield

    if scheduler:
        try:
            scheduler.stop()
        except Exception as exc:
            logging.getLogger(__name__).warning("Erro ao encerrar scheduler: %s", exc)


app = FastAPI(
    title="Publisher OS API",
    version="2.0.0",
    redirect_slashes=False,
    lifespan=lifespan_manager,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

setup_rate_limiting(app)

# Rotas
app.include_router(command_router)
app.include_router(jobs_router)
app.include_router(skills_router)
app.include_router(system_router)
app.include_router(events_router)
app.include_router(briefing_router)
app.include_router(intelligence_router)
app.include_router(cost_tracker_router)
app.include_router(creative_router)
app.include_router(pm_router)
app.include_router(assistant_router)
app.include_router(effects_router)
app.include_router(ads_router)
app.include_router(seo_router)
app.include_router(comments_router)
app.include_router(audio_router)
app.include_router(crews_router)
app.include_router(triggers_router)
app.include_router(flows_router)
app.include_router(graph_router)


# ══ MCP Tools endpoint ══
@app.get("/api/v1/mcp/tools")
async def list_mcp_tools():
    try:
        from intelligence.mcp.tools_server import TOOLS

        return {
            "tools": [{"name": t.name, "description": t.description} for t in TOOLS],
            "total": len(TOOLS),
        }
    except Exception as e:
        return {"tools": [], "total": 0, "error": str(e)}


# ══ Cockpit 3 Modos ══
from enum import Enum as PyEnum


class CockpitMode(str, PyEnum):
    CEO = "ceo"
    OPS = "ops"
    DEV = "dev"


@app.get("/api/cockpit/{mode}")
async def cockpit_mode(mode: CockpitMode):
    import redis as redis_lib

    r = redis_lib.Redis(host="redis", port=6379, decode_responses=True)

    if mode == CockpitMode.CEO:
        try:
            import psycopg2

            conn = psycopg2.connect(
                host="supabase-db",
                port=5432,
                user="postgres",
                password="r3UQy0fpwfIUXYLOFNTT3mD",
                dbname="postgres",
            )
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM jobs WHERE status = 'awaiting_approval'")
            pending = cur.fetchone()[0]
            cur.execute(
                "SELECT COUNT(*) FROM jobs WHERE status = 'published' AND created_at > CURRENT_DATE"
            )
            published = cur.fetchone()[0]
            cur.execute(
                "SELECT COUNT(*) FROM jobs WHERE status IN ('queued','running')"
            )
            active = cur.fetchone()[0]
            conn.close()
        except Exception:
            pending, published, active = 0, 0, 0

        daily_cost = float(r.get("metrics:cost:today") or 0)

        return {
            "mode": "ceo",
            "pending_approvals": pending,
            "published_today": published,
            "active_jobs": active,
            "daily_llm_cost": daily_cost,
            "recommendation": "Aprovar conteúdo pendente"
            if pending > 0
            else "Tudo em dia!",
        }

    elif mode == CockpitMode.OPS:
        crew_keys = r.keys("crew:*")
        crews = []
        for k in crew_keys[:20]:
            data = r.hgetall(k)
            data["id"] = k.replace("crew:", "")
            crews.append(data)

        trigger_keys = r.keys("trigger:*")
        triggers = []
        for k in trigger_keys[:10]:
            data = r.hgetall(k)
            data["id"] = k.replace("trigger:", "")
            triggers.append(data)

        return {
            "mode": "ops",
            "active_crews": [c for c in crews if c.get("status") == "running"],
            "failed_crews": [c for c in crews if c.get("status") == "failed"],
            "completed_crews": [c for c in crews if c.get("status") == "completed"],
            "recent_triggers": triggers[:5],
        }

    else:  # DEV
        try:
            from core.policy_engine_v2 import get_daily_spend, MODELS

            daily = get_daily_spend()
            models_data = [
                {
                    "name": m.name,
                    "cost_per_1k": m.cost_per_1k,
                    "daily_spent": daily.get(m.name, 0),
                    "daily_limit": m.max_daily_usd,
                }
                for m in MODELS
            ]
            total = sum(daily.values())
        except Exception:
            models_data = []
            total = 0.0

        return {
            "mode": "dev",
            "models": models_data,
            "total_daily_spend": total,
            "redis_keys": len(r.keys("*")),
        }


from intelligence.evaluation.content_judge import ContentJudge, JudgeVerdict
from intelligence.ml.viral_predictor import predict_engagement, train_model_from_history
from intelligence.modes.war_mode import activate_war_mode, check_war_status
from pydantic import BaseModel as PydanticBase


class JudgeRequest(PydanticBase):
    content: str
    page_id: str = "afamiliatigrereal"
    format_type: str = "carrossel"


@app.post("/api/v1/judge/evaluate")
async def judge_evaluate(request: JudgeRequest):
    judge = ContentJudge()
    verdict = judge.evaluate(request.content, request.page_id, request.format_type)
    return verdict.model_dump()


class PredictRequest(PydanticBase):
    hook: str
    body: str = ""
    page_id: str = "afamiliatigrereal"
    format_type: str = "carrossel"
    hour: int = None
    day_of_week: int = None


class WarRequest(PydanticBase):
    topic: str
    pages: list = None
    reason: str = "manual"


@app.post("/api/v1/predict/engagement")
async def predict_eng(request: PredictRequest):
    return predict_engagement(
        request.hook,
        request.body,
        request.page_id,
        request.format_type,
        request.hour,
        request.day_of_week,
    )


@app.post("/api/v1/predict/train")
async def train_predictor():
    return train_model_from_history()


@app.post("/api/v1/war-mode/activate")
async def war_activate(request: WarRequest):
    return activate_war_mode(request.topic, request.pages, request.reason)


@app.get("/api/v1/war-mode/{war_id}/status")
async def war_status(war_id: str):
    return check_war_status(war_id)


from pydantic import BaseModel as PydBase2


class ImageGenRequest(PydBase2):
    prompt: str
    width: int = 1080
    height: int = 1080


class NarrateRequest(PydBase2):
    text: str
    page_id: str = "afamiliatigrereal"
    speed: float = 1.0


@app.post("/api/v1/generate/image")
async def gen_image(request: ImageGenRequest):
    from skills.design.image_generator import generate_image

    return await generate_image(request.prompt, request.width, request.height)


@app.post("/api/v1/generate/narration")
async def gen_narration(request: NarrateRequest):
    from skills.audio.f5_tts_narrator import narrate_f5tts

    return await narrate_f5tts(request.text, request.page_id, speed=request.speed)


@app.post("/api/v1/generate/narration/edge-tts")
async def gen_narration_edge(request: NarrateRequest):
    from skills.audio.f5_tts_narrator import narrate_edge_tts

    return await narrate_edge_tts(request.text, request.page_id)


from intelligence.publishing.postiz_client import (
    publish_to_postiz,
    get_publish_queue,
    check_postiz,
)
from core.db import query
from core.queue.bullmq_bridge import enqueue_publish_job, get_job_status
from intelligence.newsletter.codigo_do_agora import generate_newsletter
from intelligence.publishing.dm_automation import (
    generate_dm_response,
    get_dm_queue,
    get_leads,
)
from intelligence.publishing.instagram_metrics_sync import sync_post_metrics
from intelligence.learning.argos_learning_loop import run_argos_learning_loop


@app.get("/api/v1/postiz/status")
async def postiz_status():
    active = await check_postiz()
    queue = await get_publish_queue()
    return {"active": active, "queue_size": len(queue)}


@app.get("/api/v1/postiz/queue")
async def postiz_queue():
    return {"queue": await get_publish_queue()}


@app.get("/api/v1/argos/publish-status")
async def argos_publish_status():
    stats = query(
        """
        SELECT
          (SELECT COUNT(*) FROM social_accounts) AS accounts_count,
          (SELECT COUNT(*) FROM posts WHERE status IN ('draft','scheduled','publishing')) AS active_queue_count,
          (SELECT COUNT(*) FROM posts WHERE status = 'published') AS published_count,
          (SELECT COUNT(*) FROM posts WHERE status = 'failed') AS failed_count
        """
    )
    row = stats[0] if stats else {}
    return {
        "online": True,
        "accounts_count": row.get("accounts_count", 0),
        "active_queue_count": row.get("active_queue_count", 0),
        "published_count": row.get("published_count", 0),
        "failed_count": row.get("failed_count", 0),
    }


@app.get("/api/v1/argos/publish-queue")
async def argos_publish_queue():
    rows = (
        query(
            """
        SELECT
          p.id,
          p.caption,
          p.media_url,
          p.media_type,
          p.status,
          p.worker_job_id,
          p.scheduled_at,
          p.published_at,
          p.created_at,
          p.ig_post_id,
          sa.name AS account_name,
          sa.platform,
          sa.id AS account_id
        FROM posts p
        JOIN social_accounts sa ON sa.id = p.account_id
        ORDER BY COALESCE(p.scheduled_at, p.created_at) DESC, p.created_at DESC
        LIMIT 100
        """
        )
        or []
    )

    items = [
        {
            "id": row.get("id"),
            "content": row.get("caption") or "(sem legenda)",
            "media_url": row.get("media_url"),
            "media_type": row.get("media_type"),
            "status": row.get("status"),
            "scheduled_at": row.get("scheduled_at"),
            "published_at": row.get("published_at"),
            "created_at": row.get("created_at"),
            "account": {
                "id": row.get("account_id"),
                "name": row.get("account_name"),
                "platform": row.get("platform"),
            },
            "ig_post_id": row.get("ig_post_id"),
        }
        for row in rows
    ]

    return {"items": items}


@app.get("/api/v1/argos/social-accounts")
async def argos_social_accounts():
    rows = (
        query(
            """
        SELECT
          id,
          platform,
          name,
          ig_user_id,
          followers_count,
          created_at,
          updated_at
        FROM social_accounts
        ORDER BY created_at DESC
        """
        )
        or []
    )
    return {"items": rows}


@app.post("/api/v1/argos/social-accounts")
async def argos_create_social_account(payload: dict):
    platform = payload.get("platform")
    name = payload.get("name")
    ig_user_id = payload.get("ig_user_id")
    access_token = payload.get("access_token")
    followers_count = int(payload.get("followers_count", 0) or 0)

    if not platform or not name:
        return {"ok": False, "error": "platform and name are required"}

    rows = (
        query(
            """
        INSERT INTO social_accounts (platform, name, ig_user_id, access_token, followers_count)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id, platform, name, ig_user_id, followers_count, created_at, updated_at
        """,
            (platform, name, ig_user_id, access_token, followers_count),
        )
        or []
    )

    return {"ok": True, "item": rows[0] if rows else None}


@app.get("/api/v1/argos/oauth/url")
async def argos_oauth_url():
    """Gera URL de autorizacao Instagram OAuth."""
    app_id = os.getenv("META_APP_ID", "")
    redirect_uri = os.getenv("META_REDIRECT_URI", "")
    if not app_id:
        return {"ok": False, "error": "META_APP_ID not configured in .env"}
    scopes = "instagram_business_basic,instagram_business_content_publish,pages_read_engagement,pages_show_list"
    params = urlencode({
        "client_id": app_id,
        "redirect_uri": redirect_uri,
        "scope": scopes,
        "response_type": "code",
    })
    url = f"https://www.facebook.com/dialog/oauth?{params}"
    return {"ok": True, "auth_url": url, "redirect_uri": redirect_uri}


@app.post("/api/v1/argos/oauth/token")
async def argos_oauth_token(payload: dict):
    """Troca code OAuth por token e atualiza contas."""
    code = payload.get("code")
    if not code:
        return {"ok": False, "error": "code is required"}

    app_id = os.getenv("META_APP_ID", "")
    app_secret = os.getenv("META_APP_SECRET", "")
    redirect_uri = os.getenv("META_REDIRECT_URI", "")
    if not app_id or not app_secret:
        return {"ok": False, "error": "META_APP_ID/META_APP_SECRET not configured"}

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"https://graph.facebook.com/v21.0/oauth/access_token",
                params={"client_id": app_id, "client_secret": app_secret, "code": code, "redirect_uri": redirect_uri},
            )
            if not resp.is_success:
                return {"ok": False, "error": f"Token exchange failed: {resp.text}"}
            short_token = resp.json().get("access_token")

            resp = await client.get(
                f"https://graph.facebook.com/v21.0/oauth/access_token",
                params={"grant_type": "fb_exchange_token", "client_id": app_id, "client_secret": app_secret, "fb_exchange_token": short_token},
            )
            if not resp.is_success:
                return {"ok": False, "error": f"Long-lived token exchange failed: {resp.text}"}
            data = resp.json()
            long_token = data["access_token"]

            resp = await client.get(
                f"https://graph.facebook.com/v21.0/me/accounts",
                params={"access_token": long_token},
            )
            if not resp.is_success:
                return {"ok": False, "error": f"Pages fetch failed: {resp.text}"}
            pages = resp.json().get("data", [])

            results = []
            for page in pages:
                page_id = page["id"]
                page_name = page["name"]
                page_token = page.get("access_token", long_token)

                resp = await client.get(
                    f"https://graph.facebook.com/v21.0/{page_id}",
                    params={"access_token": long_token, "fields": "instagram_business_account"},
                )
                if not resp.is_success:
                    continue
                ig_data = resp.json()
                ig_biz_id = ig_data.get("instagram_business_account", {}).get("id")
                if not ig_biz_id:
                    continue

                key = page_name.lower().replace(" ", "_")
                query(
                    "UPDATE social_accounts SET ig_user_id=%s, access_token=%s, updated_at=NOW() WHERE name=%s OR ig_user_id LIKE %s",
                    (ig_biz_id, page_token, key, f"placeholder_{key}"),
                )
                results.append({"page": page_name, "ig_biz_id": ig_biz_id})

            return {"ok": True, "accounts_updated": len(results), "details": results}
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.get("/api/v1/argos/oauth/callback")
async def argos_oauth_callback(
    code: str = "",
    state: str = "",
    error: str = "",
    error_description: str = "",
    error_reason: str = "",
):
    """OAuth callback — Meta redireciona aqui apos autorizacao.

    P1.5: Esta rota eh um STUB seguro. NAO troca code por token.
    Apenas confirma que a rota existe e esta acessivel.

    No futuro (P1.6+), quando Lucas autorizar OAuth real, esta rota
    fara o token exchange chamando o endpoint POST /api/v1/argos/oauth/token
    internamente.
    """
    if error:
        return {
            "status": "oauth_error",
            "error": error,
            "error_description": error_description[:200] if error_description else "",
            "error_reason": error_reason[:200] if error_reason else "",
            "next_action": "Verifique com Lucas. Possivelmente o usuario negou a autorizacao.",
        }

    if not code:
        return {
            "status": "human_required",
            "message": "OAuth callback route is reachable. Real token exchange is disabled in P1.5.",
            "next_action": "Quando Lucas autorizar, complete o fluxo OAuth no navegador. O callback recebera o code automaticamente.",
            "redirect_uri": os.getenv("META_REDIRECT_URI", ""),
        }

    return {
        "status": "received_code_dry_run",
        "message": "OAuth code received but token exchange is disabled in P1.5.",
        "code_received": True,
        "code_length": len(code),
        "state": state[:50] if state else "",
        "token_exchange": "disabled",
        "next_action": "Para trocar o code por token, use: POST /api/v1/argos/oauth/token com o code. Ou rode: python oauth_setup.py callback --code CODE",
    }


@app.get("/api/v1/argos/analytics")
async def argos_analytics():
    kpis_row = (
        query(
            """
            SELECT
              COUNT(*) FILTER (WHERE p.status = 'published') AS published_posts,
              COALESCE(SUM(pm.reach), 0) AS total_reach,
              COALESCE(SUM(pm.impressions), 0) AS total_impressions,
              COALESCE(AVG(pm.engagement_rate), 0) AS avg_engagement
            FROM posts p
            LEFT JOIN post_metrics pm ON pm.post_id = p.id
            """
        )
        or [{}]
    )[0]

    chart_rows = (
        query(
            """
        SELECT
          TO_CHAR(DATE(COALESCE(pm.collected_at, p.created_at)), 'DD/MM') AS date,
          COALESCE(SUM(pm.reach), 0) AS views,
          COALESCE(AVG(pm.engagement_rate), 0) AS engagement
        FROM posts p
        LEFT JOIN post_metrics pm ON pm.post_id = p.id
        GROUP BY DATE(COALESCE(pm.collected_at, p.created_at))
        ORDER BY DATE(COALESCE(pm.collected_at, p.created_at)) DESC
        LIMIT 7
        """
        )
        or []
    )

    ranking_rows = (
        query(
            """
        SELECT
          COALESCE(p.caption, '(sem legenda)') AS title,
          sa.platform,
          COALESCE(pm.reach, 0) AS views,
          COALESCE(pm.engagement_rate, 0) AS engagement
        FROM posts p
        JOIN social_accounts sa ON sa.id = p.account_id
        LEFT JOIN post_metrics pm ON pm.post_id = p.id
        ORDER BY COALESCE(pm.reach, 0) DESC, COALESCE(pm.engagement_rate, 0) DESC
        LIMIT 5
        """
        )
        or []
    )

    bottom_rows = list(reversed(ranking_rows[-5:])) if ranking_rows else []

    return {
        "kpis": [
            {
                "label": "Posts publicados",
                "value": int(kpis_row.get("published_posts", 0) or 0),
                "change": 0,
                "format": "number",
            },
            {
                "label": "Reach total",
                "value": int(kpis_row.get("total_reach", 0) or 0),
                "change": 0,
                "format": "number",
            },
            {
                "label": "Impressoes",
                "value": int(kpis_row.get("total_impressions", 0) or 0),
                "change": 0,
                "format": "number",
            },
            {
                "label": "Engajamento medio",
                "value": float(kpis_row.get("avg_engagement", 0) or 0),
                "change": 0,
                "format": "percent",
            },
        ],
        "chart_data": [dict(r) for r in reversed(chart_rows)],
        "top_posts": [dict(r) for r in ranking_rows[:5]],
        "bottom_posts": [dict(r) for r in bottom_rows],
        "source": "argos",
    }


@app.get("/api/v1/argos/approval-queue")
async def argos_approval_queue():
    rows = (
        query(
            """
        SELECT
          p.id,
          p.caption,
          p.media_url,
          p.media_type,
          p.status,
          p.created_at,
          sa.id AS account_id,
          sa.name AS account_name,
          sa.platform
        FROM posts p
        JOIN social_accounts sa ON sa.id = p.account_id
        WHERE p.status = 'draft'
        ORDER BY p.created_at DESC
        LIMIT 100
        """
        )
        or []
    )

    return {
        "items": [
            {
                "id": row.get("id"),
                "caption": row.get("caption") or "(sem legenda)",
                "media_url": row.get("media_url"),
                "media_type": row.get("media_type"),
                "status": row.get("status"),
                "created_at": row.get("created_at"),
                "account": {
                    "id": row.get("account_id"),
                    "name": row.get("account_name"),
                    "platform": row.get("platform"),
                },
            }
            for row in rows
        ]
    }


@app.patch("/api/v1/argos/posts/{post_id}/schedule")
async def argos_schedule_post(post_id: str, payload: dict):
    scheduled_at = payload.get("scheduled_at")
    if not scheduled_at:
        return {"ok": False, "error": "scheduled_at is required"}

    rows = (
        query(
            """
        UPDATE posts
        SET status = 'scheduled', scheduled_at = %s::timestamptz, updated_at = NOW()
        WHERE id = %s::uuid
        RETURNING id, status, scheduled_at
        """,
            (scheduled_at, post_id),
        )
        or []
    )

    return {"ok": bool(rows), "item": rows[0] if rows else None}


@app.delete("/api/v1/argos/posts/{post_id}")
async def argos_delete_post(post_id: str):
    query("DELETE FROM posts WHERE id = %s::uuid", (post_id,))
    return {"ok": True}


@app.get("/api/v1/argos/posts")
async def argos_list_posts():
    rows = (
        query(
            """
        SELECT
          p.id,
          p.caption,
          p.media_url,
          p.media_type,
          p.status,
          p.scheduled_at,
          p.published_at,
          p.created_at,
          sa.id AS account_id,
          sa.name AS account_name,
          sa.platform
        FROM posts p
        JOIN social_accounts sa ON sa.id = p.account_id
        ORDER BY p.created_at DESC
        LIMIT 100
        """
        )
        or []
    )

    return {
        "items": [
            {
                "id": row.get("id"),
                "caption": row.get("caption") or "(sem legenda)",
                "media_url": row.get("media_url"),
                "media_type": row.get("media_type"),
                "status": row.get("status"),
                "worker_job_id": row.get("worker_job_id"),
                "scheduled_at": row.get("scheduled_at"),
                "published_at": row.get("published_at"),
                "created_at": row.get("created_at"),
                "account": {
                    "id": row.get("account_id"),
                    "name": row.get("account_name"),
                    "platform": row.get("platform"),
                },
            }
            for row in rows
        ]
    }


@app.post("/api/v1/argos/posts")
async def argos_create_post(payload: dict):
    account_id = payload.get("account_id")
    caption = payload.get("caption")
    media_url = payload.get("media_url")
    media_type = payload.get("media_type") or "IMAGE"
    format_type = payload.get("format") or "single"
    status = payload.get("status") or "draft"

    if not account_id or not caption:
        return {"ok": False, "error": "account_id and caption are required"}

    rows = (
        query(
            """
        INSERT INTO posts (account_id, caption, media_url, media_type, format, status)
        VALUES (%s::uuid, %s, %s, %s, %s, %s)
        RETURNING id, caption, media_url, media_type, format, status, created_at
        """,
            (account_id, caption, media_url, media_type, format_type, status),
        )
        or []
    )

    return {"ok": True, "item": rows[0] if rows else None}


@app.post("/api/v1/argos/posts/{post_id}/enqueue")
async def argos_enqueue_post(post_id: str):
    rows = (
        query(
            """
        SELECT
          p.id,
          p.caption,
          p.media_url,
          p.media_type,
          p.status,
          sa.id AS account_id
        FROM posts p
        JOIN social_accounts sa ON sa.id = p.account_id
        WHERE p.id = %s::uuid
        LIMIT 1
        """,
            (post_id,),
        )
        or []
    )

    if not rows:
        return {"ok": False, "error": "post not found"}

    post = rows[0]
    if post.get("status") not in ("scheduled", "draft", "failed"):
        return {
            "ok": False,
            "error": f"post status {post.get('status')} cannot be enqueued",
        }

    job_id = await enqueue_publish_job(
        account_id=str(post.get("account_id")),
        post_data={
            "id": str(post.get("id")),
            "caption": post.get("caption") or "",
            "mediaUrl": post.get("media_url") or "",
            "mediaType": (post.get("media_type") or "IMAGE").upper(),
        },
    )

    query(
        "UPDATE posts SET status = 'publishing', worker_job_id = %s, updated_at = NOW() WHERE id = %s::uuid",
        (job_id, post_id),
    )

    return {"ok": True, "job_id": job_id, "post_id": post_id}


@app.post("/api/v1/argos/posts/enqueue-ready")
async def argos_enqueue_ready_posts():
    rows = (
        query(
            """
        SELECT
          p.id,
          p.caption,
          p.media_url,
          p.media_type,
          sa.id AS account_id
        FROM posts p
        JOIN social_accounts sa ON sa.id = p.account_id
        WHERE p.status = 'scheduled'
          AND (p.scheduled_at IS NULL OR p.scheduled_at <= NOW())
        ORDER BY COALESCE(p.scheduled_at, p.created_at) ASC
        LIMIT 25
        """
        )
        or []
    )

    enqueued = []
    for post in rows:
        job_id = await enqueue_publish_job(
            account_id=str(post.get("account_id")),
            post_data={
                "id": str(post.get("id")),
                "caption": post.get("caption") or "",
                "mediaUrl": post.get("media_url") or "",
                "mediaType": (post.get("media_type") or "IMAGE").upper(),
            },
        )
        query(
            "UPDATE posts SET status = 'publishing', worker_job_id = %s, updated_at = NOW() WHERE id = %s::uuid",
            (job_id, str(post.get("id"))),
        )
        enqueued.append({"post_id": str(post.get("id")), "job_id": job_id})

    return {"ok": True, "count": len(enqueued), "items": enqueued}


@app.get("/api/v1/argos/publish-ops")
async def argos_publish_ops():
    rows = (
        query(
            """
        SELECT id, status, worker_job_id
        FROM posts
        WHERE worker_job_id IS NOT NULL
        ORDER BY created_at DESC
        LIMIT 50
        """
        )
        or []
    )

    items = []
    for row in rows:
        job_id = row.get("worker_job_id")
        status_info = await get_job_status(job_id) if job_id else None
        items.append(
            {
                "post_id": row.get("id"),
                "post_status": row.get("status"),
                "worker_job_id": job_id,
                "job": status_info,
            }
        )

    return {"items": items}


@app.post("/api/v1/argos/metrics-sync")
async def argos_metrics_sync(limit: int = 20):
    return await sync_post_metrics(limit=limit)


@app.post("/api/v1/argos/learning-loop")
async def argos_learning_loop(limit: int = 10):
    return run_argos_learning_loop(limit=limit)


@app.post("/api/v1/newsletter/generate")
async def newsletter_gen(topic: str = "viagem em família", edition: int = 1):
    return await generate_newsletter(topic, edition)


@app.post("/api/v1/dm/respond")
async def dm_respond(message: str, page_id: str = "afamiliatigrereal"):
    return generate_dm_response(message, page_id)


@app.get("/api/v1/dm/queue")
async def dm_queue():
    return {"queue": get_dm_queue()}


@app.get("/api/v1/dm/leads")
async def dm_leads():
    return {"leads": get_leads()}


@app.get("/")
async def root():
    return {"service": "Publisher OS API", "version": "2.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


from intelligence.memory.memory_service import (
    get_context_for_production,
    get_top_hooks,
    CATEGORIES,
)


@app.get("/api/v1/memory/context")
async def memory_context(
    page_id: str = "afamiliatigrereal", topic: str = "", format_type: str = "carrossel"
):
    """Historical RAG: contexto completo antes de produzir."""
    return get_context_for_production(page_id, topic, format_type)


@app.get("/api/v1/memory/hooks")
async def memory_hooks(
    page_id: str = "afamiliatigrereal",
    format_type: str = "",
    min_engagement: float = 0.0,
    limit: int = 5,
):
    return {"hooks": get_top_hooks(page_id, format_type, min_engagement, limit)}


@app.get("/api/v1/memory/categories")
async def memory_categories():
    return CATEGORIES


from intelligence.ab_testing.trial_reels import (
    create_ab_test,
    select_winner,
    list_ab_tests,
)
from intelligence.gamification.xp_system import award_xp, get_profile


class ABRequest(PydBase2):
    topic: str
    page_id: str = "afamiliatigrereal"


@app.post("/api/v1/ab-test/create")
async def ab_create(request: ABRequest):
    test = create_ab_test(request.topic, request.page_id)
    award_xp("ab_test_created")
    return test.model_dump()


@app.post("/api/v1/ab-test/{test_id}/winner")
async def ab_winner(test_id: str, winner: str = "auto"):
    return select_winner(test_id, winner)


@app.get("/api/v1/ab-test/list")
async def ab_list():
    return {"tests": list_ab_tests()}


@app.post("/api/v1/xp/award")
async def xp_award(action: str = "content_produced"):
    return award_xp(action)


@app.get("/api/v1/xp/profile")
async def xp_profile():
    return get_profile()


@app.get("/api/health/credentials")
async def health_credentials():
    watcher = CredentialWatcher()
    results = await watcher.check_all()
    return {
        name: {
            "status": h.status.value,
            "latency_ms": round(h.latency_ms, 1),
            "detail": getattr(h, "detail", None) or getattr(h, "error", None),
            "impact": getattr(h, "impact", None),
        }
        for name, h in results.items()
    }
