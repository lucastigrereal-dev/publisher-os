"""Publisher OS — API Gateway."""

import logging
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.api.routes.command import router as command_router
from core.api.routes.jobs import router as jobs_router
from core.api.routes.skills import router as skills_router
from core.api.routes.system import router as system_router
from core.api.routes.events import router as events_router
from core.api.routes.briefing import router as briefing_router
from core.api.routes.intelligence import router as intelligence_router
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

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

app = FastAPI(title="Publisher OS API", version="2.0.0", redirect_slashes=False)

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
        return {"tools": [{"name": t.name, "description": t.description} for t in TOOLS], "total": len(TOOLS)}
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
            conn = psycopg2.connect(host="supabase-db", port=5432, user="postgres", password="r3UQy0fpwfIUXYLOFNTT3mD", dbname="postgres")
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM jobs WHERE status = 'awaiting_approval'")
            pending = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM jobs WHERE status = 'published' AND created_at > CURRENT_DATE")
            published = cur.fetchone()[0]
            cur.execute("SELECT COUNT(*) FROM jobs WHERE status IN ('queued','running')")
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
            "recommendation": "Aprovar conteúdo pendente" if pending > 0 else "Tudo em dia!"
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
            "recent_triggers": triggers[:5]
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
                    "daily_limit": m.max_daily_usd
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
    return predict_engagement(request.hook, request.body, request.page_id, request.format_type, request.hour, request.day_of_week)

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


from intelligence.publishing.postiz_client import publish_to_postiz, get_publish_queue, check_postiz
from intelligence.newsletter.codigo_do_agora import generate_newsletter
from intelligence.publishing.dm_automation import generate_dm_response, get_dm_queue, get_leads

@app.get("/api/v1/postiz/status")
async def postiz_status():
    active = await check_postiz()
    queue = await get_publish_queue()
    return {"active": active, "queue_size": len(queue)}

@app.get("/api/v1/postiz/queue")
async def postiz_queue():
    return {"queue": await get_publish_queue()}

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


from intelligence.memory.memory_service import get_context_for_production, get_top_hooks, CATEGORIES

@app.get("/api/v1/memory/context")
async def memory_context(page_id: str = "afamiliatigrereal", topic: str = "", format_type: str = "carrossel"):
    """Historical RAG: contexto completo antes de produzir."""
    return get_context_for_production(page_id, topic, format_type)

@app.get("/api/v1/memory/hooks")
async def memory_hooks(page_id: str = "afamiliatigrereal", format_type: str = "", min_engagement: float = 0.0, limit: int = 5):
    return {"hooks": get_top_hooks(page_id, format_type, min_engagement, limit)}

@app.get("/api/v1/memory/categories")
async def memory_categories():
    return CATEGORIES


from intelligence.ab_testing.trial_reels import create_ab_test, select_winner, list_ab_tests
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
