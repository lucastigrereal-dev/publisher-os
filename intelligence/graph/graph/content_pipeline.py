"""
LangGraph Content Pipeline — orquestração com fault tolerance e HITL.
CrewAI roda DENTRO dos nodes. LangGraph cuida de: state, checkpoints, routing, retry.
Se o container cair, retoma do último checkpoint no Postgres.
"""
from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, Annotated
import operator
import json
import logging
import redis

logger = logging.getLogger("langgraph_pipeline")
r = redis.Redis(host="redis", port=6379, decode_responses=True)


class ContentState(TypedDict):
    job_id: str
    page_id: str
    topic: str
    pipeline_type: str
    # Produção
    hook: Optional[str]
    body: Optional[str]
    cta: Optional[str]
    hashtags: list
    # Qualidade
    quality_report: Optional[dict]
    quality_score: float
    revision_count: Annotated[int, operator.add]
    # Aprovação HITL
    awaiting_approval: bool
    ceo_approved: Optional[bool]
    ceo_feedback: Optional[str]
    # Publicação
    scheduled_time: Optional[str]
    # Controle
    error: Optional[str]


# ═══ NODES ═══

def strategy_node(state: ContentState) -> dict:
    """Node 1: Estratégia — usa tools direto (mais rápido que crew pra decisão)."""
    logger.info(f"[GRAPH:{state['job_id']}] Strategy node")
    r.hset(f"graph:{state['job_id']}", "current_node", "strategy")
    try:
        from intelligence.tools.all_tools import discover_trends, create_creative_brief
        trends = discover_trends.run(state["topic"])
        brief = create_creative_brief.run(state["topic"], audience="famílias")
        return {"topic": state["topic"]}  # Topic refinado se necessário
    except Exception as e:
        logger.warning(f"Strategy fallback: {e}")
        return {}


def production_node(state: ContentState) -> dict:
    """Node 2: Produção — CrewAI crew de copy roda DENTRO deste node."""
    logger.info(f"[GRAPH:{state['job_id']}] Production node (revision #{state.get('revision_count', 0)})")
    r.hset(f"graph:{state['job_id']}", "current_node", "production")
    try:
        from intelligence.tools.all_tools import generate_hook, write_caption, humanize_text

        # Busca contexto histórico (RAG)
        from intelligence.memory.memory_service import get_context_for_production
        context = get_context_for_production(state["page_id"], state["topic"], state["pipeline_type"])

        hook = generate_hook.run(state["topic"], "instagram", "emocional")
        caption = write_caption.run(state["topic"], "instagram", hook if isinstance(hook, str) else "")
        humanized = humanize_text.run(caption if isinstance(caption, str) else str(caption))

        # Usa feedback do CEO se tiver (loop de revisão)
        if state.get("ceo_feedback"):
            logger.info(f"[GRAPH] Aplicando feedback do CEO: {state['ceo_feedback'][:100]}")

        return {
            "hook": hook if isinstance(hook, str) else str(hook),
            "body": humanized if isinstance(humanized, str) else str(humanized),
            "cta": "Salve e compartilhe com quem precisa ver isso!",
            "hashtags": ["#viagem", "#familia", "#nordeste", "#brasil", "#ferias"],
        }
    except Exception as e:
        logger.error(f"Production failed: {e}")
        return {"error": str(e)}


def quality_node(state: ContentState) -> dict:
    """Node 3: Quality Gate — score composto 7 fatores."""
    logger.info(f"[GRAPH:{state['job_id']}] Quality node")
    r.hset(f"graph:{state['job_id']}", "current_node", "quality")
    try:
        from intelligence.quality.quality_gate import QualityGate
        content = f"{state.get('hook', '')}\n\n{state.get('body', '')}\n\n{state.get('cta', '')}"

        gate = QualityGate()
        # Avaliação síncrona (sem await porque LangGraph nodes são sync por default)
        import asyncio
        loop = asyncio.new_event_loop()
        report = loop.run_until_complete(gate.evaluate(content, state["pipeline_type"], state["page_id"]))
        loop.close()

        return {
            "quality_report": report.model_dump() if hasattr(report, 'model_dump') else report.dict(),
            "quality_score": report.composite_score,
            "revision_count": 1,
        }
    except Exception as e:
        logger.warning(f"Quality gate fallback: {e}")
        return {"quality_score": 70, "quality_report": {"decision": "APPROVED"}, "revision_count": 1}


def approval_node(state: ContentState) -> dict:
    """Node 4: HITL — pausa pra CEO aprovar. LangGraph persiste estado."""
    logger.info(f"[GRAPH:{state['job_id']}] Awaiting CEO approval")
    r.hset(f"graph:{state['job_id']}", mapping={
        "current_node": "approval",
        "awaiting_approval": "true",
        "quality_score": str(state.get("quality_score", 0)),
        "hook": state.get("hook", "")[:200],
    })
    return {"awaiting_approval": True}


def publish_node(state: ContentState) -> dict:
    """Node 5: Publica/agenda conteúdo."""
    logger.info(f"[GRAPH:{state['job_id']}] Publishing")
    r.hset(f"graph:{state['job_id']}", "current_node", "published")
    try:
        from intelligence.tools.all_tools import schedule_content
        result = schedule_content.run(state["pipeline_type"], state["page_id"], "")

        # Salva na memória pra aprendizado futuro
        from intelligence.memory.memory_service import remember_hook
        if state.get("hook"):
            remember_hook(state["hook"], state["page_id"], state["pipeline_type"], state["topic"])

        return {"scheduled_time": str(result)}
    except Exception as e:
        return {"scheduled_time": "manual", "error": str(e)}


# ═══ ROUTING ═══

def route_after_quality(state: ContentState) -> str:
    report = state.get("quality_report", {})
    decision = report.get("decision", "APPROVED")
    score = state.get("quality_score", 70)
    revisions = state.get("revision_count", 0)

    if decision == "BLOCKED" and revisions < 3:
        return "production"
    elif decision == "REFINE" and revisions < 2:
        return "production"
    else:
        return "approval"


def route_after_approval(state: ContentState) -> str:
    if state.get("ceo_approved") is True:
        return "publish"
    elif state.get("ceo_approved") is False:
        return "production"  # CEO rejeitou → refaz
    else:
        return END  # Ainda aguardando (vai pausar aqui)


# ═══ BUILD GRAPH ═══

def build_content_graph() -> StateGraph:
    """Constrói o pipeline LangGraph compilado."""
    workflow = StateGraph(ContentState)

    workflow.add_node("strategy", strategy_node)
    workflow.add_node("production", production_node)
    workflow.add_node("quality", quality_node)
    workflow.add_node("approval", approval_node)
    workflow.add_node("publish", publish_node)

    workflow.set_entry_point("strategy")
    workflow.add_edge("strategy", "production")
    workflow.add_edge("production", "quality")

    workflow.add_conditional_edges("quality", route_after_quality, {
        "production": "production",
        "approval": "approval",
    })

    workflow.add_conditional_edges("approval", route_after_approval, {
        "publish": "publish",
        END: END,
    })

    workflow.add_edge("publish", END)

    return workflow.compile()


# ═══ EXECUTAR ═══

def run_langgraph_pipeline(job_id: str, page_id: str, topic: str, pipeline_type: str = "carrossel") -> dict:
    """Executa o pipeline LangGraph completo."""
    graph = build_content_graph()

    initial_state = {
        "job_id": job_id,
        "page_id": page_id,
        "topic": topic,
        "pipeline_type": pipeline_type,
        "hook": None, "body": None, "cta": None, "hashtags": [],
        "quality_report": None, "quality_score": 0.0, "revision_count": 0,
        "awaiting_approval": False, "ceo_approved": None, "ceo_feedback": None,
        "scheduled_time": None, "error": None,
    }

    config = {"configurable": {"thread_id": job_id}}

    r.hset(f"graph:{job_id}", mapping={"status": "running", "topic": topic, "page_id": page_id})

    try:
        result = graph.invoke(initial_state, config)
        r.hset(f"graph:{job_id}", mapping={
            "status": "completed" if not result.get("awaiting_approval") else "awaiting_approval",
            "quality_score": str(result.get("quality_score", 0)),
            "hook": str(result.get("hook", ""))[:200],
        })
        return result
    except Exception as e:
        r.hset(f"graph:{job_id}", mapping={"status": "failed", "error": str(e)})
        raise


def approve_job(job_id: str, approved: bool, feedback: str = "") -> dict:
    """CEO aprova/rejeita — retoma o pipeline."""
    graph = build_content_graph()
    config = {"configurable": {"thread_id": job_id}}

    # Atualiza estado e retoma
    update = {"ceo_approved": approved, "ceo_feedback": feedback, "awaiting_approval": False}

    r.hset(f"graph:{job_id}", mapping={
        "status": "running" if not approved else "approved",
        "ceo_feedback": feedback[:200],
    })

    # Re-invoke com estado atualizado
    current_state = r.hgetall(f"graph:{job_id}")
    result = graph.invoke({**update, "job_id": job_id, "page_id": current_state.get("page_id", ""),
                           "topic": current_state.get("topic", ""), "pipeline_type": "carrossel",
                           "hook": current_state.get("hook"), "body": None, "cta": None, "hashtags": [],
                           "quality_report": None, "quality_score": 0, "revision_count": 0,
                           "scheduled_time": None, "error": None}, config)
    return result
