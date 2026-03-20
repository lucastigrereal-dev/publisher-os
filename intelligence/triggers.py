"""
Triggers autônomos do JARVIS.
Chamados pelo n8n via cron ou webhook.
Executam crews sem intervenção do CEO.
"""
from fastapi import APIRouter, BackgroundTasks
from intelligence.crews.content_crew import run_content_production
from intelligence.memory.memory_service import remember, recall
import redis
import json
import uuid
import logging
from datetime import datetime, date
import os

logger = logging.getLogger("triggers")
router = APIRouter(prefix="/api/v1/triggers", tags=["Triggers"])


def _get_redis():
    return redis.Redis(
        host=os.getenv("REDIS_HOST", "redis"),
        port=int(os.getenv("REDIS_PORT", 6379)),
        decode_responses=True
    )


@router.post("/morning-briefing")
async def morning_briefing(background_tasks: BackgroundTasks):
    """
    TRIGGER MATINAL (06h) — n8n chama isso todo dia.
    1. Checa trends
    2. Verifica calendário de hoje
    3. Se tem gaps, dispara crew de produção
    4. Gera briefing pro CEO
    """
    job_id = f"morning-{date.today().isoformat()}-{str(uuid.uuid4())[:4]}"
    r = _get_redis()

    def _run():
        try:
            r.hset(f"trigger:{job_id}", mapping={
                "status": "running",
                "type": "morning_briefing",
                "started_at": datetime.now().isoformat()
            })
            r.expire(f"trigger:{job_id}", 86400 * 7)

            from skills.strategy.ceo_assistant import CeoAssistant
            briefing = CeoAssistant().briefing()

            empty_slots = 0
            if isinstance(briefing, dict):
                empty_slots = briefing.get("empty_slots", 0) or briefing.get("pm_status", {}).get("empty_slots", 0) if isinstance(briefing.get("pm_status"), dict) else 0

            results = {"briefing": briefing, "auto_produced": []}

            if empty_slots > 0:
                good_topics = recall("temas que performaram bem recentemente", "viral_patterns", limit=3)
                default_topics = [
                    "dicas de viagem barata pelo Brasil",
                    "destinos para família com crianças",
                    "praias escondidas do nordeste"
                ]
                topics = good_topics if good_topics else default_topics
                pages = ["afamiliatigrereal", "agenteviajabrasil", "oquecomeremnatal",
                         "ondeirolimpia", "oinatalrn", "lucastigrereal"]

                for i, topic in enumerate(topics[:min(2, empty_slots)]):
                    page = pages[i % len(pages)]
                    try:
                        result = run_content_production(
                            topic=topic if isinstance(topic, str) else str(topic),
                            page=page,
                            format_type="carrossel"
                        )
                        results["auto_produced"].append({"topic": topic, "page": page, "status": "ok"})
                        try:
                            from intelligence.gamification.xp_system import award_xp
                            award_xp("content_produced")
                        except Exception:
                            pass
                    except Exception as e:
                        results["auto_produced"].append({"topic": topic, "page": page, "status": f"erro: {str(e)[:100]}"})

            r.hset(f"trigger:{job_id}", mapping={
                "status": "completed",
                "result": json.dumps(results, ensure_ascii=False, default=str)[:2000],
                "completed_at": datetime.now().isoformat()
            })

            remember(
                f"Briefing matinal {date.today()}: {empty_slots} slots vazios, {len(results['auto_produced'])} produzidos automaticamente",
                "ceo_feedback"
            )

        except Exception as e:
            logger.error(f"Morning briefing failed: {e}")
            r.hset(f"trigger:{job_id}", mapping={"status": "failed", "error": str(e)[:500]})

    background_tasks.add_task(_run)
    return {"job_id": job_id, "status": "triggered", "type": "morning_briefing"}


@router.post("/evening-calendar-check")
async def evening_calendar_check(background_tasks: BackgroundTasks):
    """
    TRIGGER NOTURNO (21h) — n8n chama isso toda noite.
    Verifica se calendário de amanhã está vazio.
    Se vazio, produz conteúdo de emergência.
    """
    job_id = f"evening-{date.today().isoformat()}-{str(uuid.uuid4())[:4]}"
    r = _get_redis()

    def _run():
        try:
            r.hset(f"trigger:{job_id}", mapping={
                "status": "running",
                "type": "evening_check",
                "started_at": datetime.now().isoformat()
            })
            r.expire(f"trigger:{job_id}", 86400 * 7)

            from skills.strategy.project_manager import ProjectManager
            pm_status = ProjectManager().check()

            tomorrow_empty = 0
            if isinstance(pm_status, dict):
                tomorrow_empty = pm_status.get("empty_calendar_slots", 0)

            results = {"pm_status": pm_status, "emergency_produced": []}

            if tomorrow_empty > 0:
                logger.info(f"Calendário de amanhã tem {tomorrow_empty} slots vazios! Produzindo emergência...")
                emergency_topics = [
                    "lugares incríveis para viajar no feriado",
                    "roteiro de fim de semana com família"
                ]
                pages = ["afamiliatigrereal", "agenteviajabrasil"]
                for i, topic in enumerate(emergency_topics[:min(2, tomorrow_empty)]):
                    try:
                        result = run_content_production(
                            topic=topic, page=pages[i % len(pages)], format_type="reel"
                        )
                        results["emergency_produced"].append({"topic": topic, "status": "ok"})
                    except Exception as e:
                        results["emergency_produced"].append({"topic": topic, "status": f"erro: {str(e)[:100]}"})

            r.hset(f"trigger:{job_id}", mapping={
                "status": "completed",
                "result": json.dumps(results, ensure_ascii=False, default=str)[:2000],
                "completed_at": datetime.now().isoformat()
            })

        except Exception as e:
            logger.error(f"Evening check failed: {e}")
            r.hset(f"trigger:{job_id}", mapping={"status": "failed", "error": str(e)[:500]})

    background_tasks.add_task(_run)
    return {"job_id": job_id, "status": "triggered", "type": "evening_calendar_check"}


@router.post("/low-engagement-alert")
async def low_engagement_alert(background_tasks: BackgroundTasks):
    """
    TRIGGER DE MÉTRICAS — n8n chama quando detecta engagement baixo.
    Analisa o que deu errado e sugere melhorias.
    """
    job_id = f"engagement-{str(uuid.uuid4())[:8]}"
    r = _get_redis()

    def _run():
        try:
            r.hset(f"trigger:{job_id}", mapping={
                "status": "running",
                "type": "engagement_alert",
                "started_at": datetime.now().isoformat()
            })
            r.expire(f"trigger:{job_id}", 86400 * 7)

            from skills.strategy.ceo_assistant import CeoAssistant
            analysis = CeoAssistant().briefing()

            remember(
                f"Alerta de engagement baixo detectado em {date.today()}. Análise: {str(analysis)[:200]}",
                "viral_patterns"
            )

            r.hset(f"trigger:{job_id}", mapping={
                "status": "completed",
                "result": json.dumps({"analysis": analysis}, ensure_ascii=False, default=str)[:2000],
                "completed_at": datetime.now().isoformat()
            })
        except Exception as e:
            logger.error(f"Engagement alert failed: {e}")
            r.hset(f"trigger:{job_id}", mapping={"status": "failed", "error": str(e)[:500]})

    background_tasks.add_task(_run)
    return {"job_id": job_id, "status": "triggered", "type": "engagement_alert"}


@router.post("/optimize-hooks")
async def trigger_hook_optimization(background_tasks: BackgroundTasks):
    """
    TRIGGER SEMANAL (domingo 23h) — n8n chama isso.
    Roda DSPy pra otimizar hooks baseado em métricas reais.
    """
    job_id = f"dspy-{date.today().isoformat()}"
    r = _get_redis()

    def _run():
        try:
            r.hset(f"trigger:{job_id}", mapping={
                "status": "running",
                "type": "dspy_optimization",
                "started_at": datetime.now().isoformat()
            })
            r.expire(f"trigger:{job_id}", 86400 * 7)

            from intelligence.learning.hook_optimizer import optimize_hooks
            result = optimize_hooks()

            r.hset(f"trigger:{job_id}", mapping={
                "status": "completed",
                "result": json.dumps(result, ensure_ascii=False, default=str)[:2000],
                "completed_at": datetime.now().isoformat()
            })
        except Exception as e:
            logger.error(f"DSPy optimization failed: {e}")
            r.hset(f"trigger:{job_id}", mapping={"status": "failed", "error": str(e)[:500]})

    background_tasks.add_task(_run)
    return {"job_id": job_id, "status": "triggered", "type": "dspy_optimization"}


@router.get("/history")
async def trigger_history():
    """Lista histórico de triggers executados."""
    r = _get_redis()
    keys = r.keys("trigger:*")
    triggers = []
    for key in sorted(keys, reverse=True)[:20]:
        data = r.hgetall(key)
        data["id"] = key.replace("trigger:", "")
        triggers.append(data)
    return {"triggers": triggers, "total": len(triggers)}
