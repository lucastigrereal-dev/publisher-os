"""
JarvisMemory - memoria enriquecida com Qdrant direto.
Cada memoria tem: entidade, contexto, timestamp, origem, confianca, validade, engagement.
Workaround mem0+Qdrant: usa qdrant_client pra queries avancadas.
"""
import os
import logging
from datetime import datetime, date

logger = logging.getLogger("jarvis_memory")

_memory_instance = None
_qdrant_client = None
_mem0_unavailable_logged = False


def get_memory():
    global _memory_instance, _mem0_unavailable_logged
    if _memory_instance is not None:
        return _memory_instance
    try:
        from mem0 import Memory
        config = {
            "vector_store": {
                "provider": "qdrant",
                "config": {
                    "host": os.getenv("QDRANT_HOST", "qdrant"),
                    "port": int(os.getenv("QDRANT_PORT", 6333)),
                    "collection_name": "jarvis_memory_v2",
                    "embedding_model_dims": 768,
                },
            },
            "llm": {
                "provider": "openai",
                "config": {
                    "model": "qwen2.5:7b",
                    "openai_base_url": "http://ollama:11434/v1",
                    "api_key": "ollama",
                },
            },
            "embedder": {
                "provider": "openai",
                "config": {
                    "model": "nomic-embed-text",
                    "openai_base_url": "http://ollama:11434/v1",
                    "api_key": "ollama",
                    "embedding_dims": 768,
                },
            },
        }
        _memory_instance = Memory.from_config(config)
        logger.info("mem0 v2 inicializado com Qdrant OK")
        return _memory_instance
    except Exception as e:
        if not _mem0_unavailable_logged:
            logger.info(f"mem0 nao disponivel no ambiente atual: {e}")
            _mem0_unavailable_logged = True
        return None


def get_qdrant():
    global _qdrant_client
    if _qdrant_client is not None:
        return _qdrant_client
    try:
        from qdrant_client import QdrantClient
        _qdrant_client = QdrantClient(host="qdrant", port=6333)
        return _qdrant_client
    except Exception as e:
        logger.warning(f"Qdrant client nao disponivel: {e}")
        return None


def remember(content: str, category: str, metadata: dict = None):
    """Salva memoria com metadata enriquecida."""
    mem = get_memory()
    if mem is None:
        return
    try:
        enriched_metadata = {
            "category": category,
            "date_recorded": str(date.today()),
            "timestamp": datetime.utcnow().isoformat(),
            "confidence": 0.5,
            **(metadata or {}),
        }
        mem.add(
            messages=[{"role": "assistant", "content": content}],
            user_id=f"jarvis_{category}",
            metadata=enriched_metadata,
        )
        logger.info(f"[MEMORY] Salvo em '{category}': {content[:80]}...")
    except Exception as e:
        logger.error(f"[MEMORY] Erro salvando: {e}")


def remember_hook(
    hook_text: str,
    page_id: str,
    format_type: str,
    topic: str,
    engagement_rate: float = 0.0,
    views: int = 0,
    saves: int = 0,
    organic: bool = True,
):
    """Salva hook com metadata completa."""
    remember(
        content=f"Hook alta performance: {hook_text}",
        category="hooks",
        metadata={
            "page_id": page_id,
            "format": format_type,
            "topic": topic,
            "engagement_rate": engagement_rate,
            "views": views,
            "saves": saves,
            "save_rate": saves / views if views > 0 else 0,
            "organic": organic,
            "confidence": min(1.0, views / 10000),
            "saturated": False,
        },
    )


def remember_performance(
    job_id: str,
    page_id: str,
    content_type: str,
    metrics: dict,
    quality_score: float = 0,
):
    """Salva resultado de publicacao - alimenta loop aprendizado."""
    remember(
        content=f"Performance publicacao job={job_id}: engagement={metrics.get('engagement_rate', 0)}",
        category="performance",
        metadata={
            "job_id": job_id,
            "page_id": page_id,
            "content_type": content_type,
            "engagement_rate": metrics.get("engagement_rate", 0),
            "reach": metrics.get("reach", 0),
            "saves": metrics.get("saves", 0),
            "shares": metrics.get("shares", 0),
            "quality_score": quality_score,
            "confidence": 1.0,
        },
    )


def recall(query: str, category: str, limit: int = 5) -> list:
    """Busca memorias relevantes."""
    mem = get_memory()
    if mem is None:
        return []
    try:
        results = mem.search(query=query, user_id=f"jarvis_{category}", limit=limit)
        memories = []
        for r in results.get("results", results if isinstance(results, list) else []):
            if isinstance(r, dict):
                memories.append(r.get("memory", r.get("text", str(r))))
            else:
                memories.append(str(r))
        logger.info(f"[MEMORY] Recall '{category}': {len(memories)} encontradas")
        return memories
    except Exception as e:
        logger.error(f"[MEMORY] Erro recall: {e}")
        return []


def get_top_hooks(page_id: str, format_type: str = "", min_engagement: float = 0.0, limit: int = 5) -> list:
    """Busca hooks de alta performance com filtros avancados via Qdrant direto."""
    qdrant = get_qdrant()
    if qdrant is None:
        return recall(f"hook {page_id} {format_type}", "hooks", limit)

    try:
        from qdrant_client.models import Filter, FieldCondition, MatchValue, Range

        must_conditions = [
            FieldCondition(key="metadata.category", match=MatchValue(value="hooks")),
            FieldCondition(key="metadata.page_id", match=MatchValue(value=page_id)),
        ]
        if format_type:
            must_conditions.append(
                FieldCondition(key="metadata.format", match=MatchValue(value=format_type))
            )
        if min_engagement > 0:
            must_conditions.append(
                FieldCondition(key="metadata.engagement_rate", range=Range(gte=min_engagement))
            )

        results = qdrant.scroll(
            collection_name="jarvis_memory_v2",
            scroll_filter=Filter(must=must_conditions),
            limit=limit,
            with_payload=True,
        )

        hooks = []
        for point in results[0]:
            payload = point.payload or {}
            meta = payload.get("metadata", payload)
            hooks.append(
                {
                    "hook": payload.get("content", payload.get("memory", "")),
                    "engagement_rate": meta.get("engagement_rate", 0),
                    "views": meta.get("views", 0),
                    "format": meta.get("format", ""),
                    "date": meta.get("date_recorded", ""),
                }
            )
        return hooks
    except Exception as e:
        logger.warning(f"[MEMORY] Qdrant query falhou: {e}. Usando mem0 fallback.")
        return recall(f"hook {page_id}", "hooks", limit)


def get_context_for_production(page_id: str, topic: str, format_type: str = "carrossel") -> dict:
    """
    HISTORICAL RAG - busca contexto completo antes de produzir.
    Agente recebe: top hooks, temas saturados, padroes virais.
    """
    context = {
        "top_hooks": [],
        "saturated_topics": [],
        "viral_patterns": [],
        "golden_hours": [],
    }

    try:
        context["top_hooks"] = get_top_hooks(page_id, format_type, min_engagement=0.02, limit=5)
    except Exception:
        pass

    try:
        context["saturated_topics"] = recall(f"temas saturados {page_id}", "saturated_topics", limit=3)
    except Exception:
        pass

    try:
        context["viral_patterns"] = recall(f"padroes virais {topic} {format_type}", "viral_patterns", limit=3)
    except Exception:
        pass

    try:
        context["golden_hours"] = recall(f"melhor horario {page_id}", "golden_hours", limit=2)
    except Exception:
        pass

    return context


CATEGORIES = {
    "hooks": "Hooks com metricas de performance",
    "golden_hours": "Melhores horarios por pagina/dia",
    "ceo_feedback": "Feedback do CEO sobre outputs",
    "viral_patterns": "Padroes de conteudo viral",
    "saturated_topics": "Temas usados demais",
    "performance": "Resultados reais de publicacao",
}
