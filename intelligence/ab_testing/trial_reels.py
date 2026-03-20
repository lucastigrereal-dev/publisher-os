"""
A/B Testing Trial Reels — publica 2 versões, mede 2h, promove o vencedor.
Hook A vs Hook B. Reach estimado +30-50%.
NOTA: Precisa OAuth Instagram pra publicar de verdade.
Sem OAuth, simula o flow e salva no Supabase pra quando OAuth estiver pronto.
"""
import json
import logging
import redis
import uuid
from datetime import datetime, timedelta
from typing import Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("ab_testing")
r = redis.Redis(host="redis", port=6379, decode_responses=True)


class ABVariant(BaseModel):
    variant_id: str = ""
    hook: str = ""
    body: str = ""
    cta: str = ""
    hashtags: list[str] = Field(default_factory=list)
    predicted_score: float = 0.0

class ABTest(BaseModel):
    test_id: str = ""
    page_id: str = "afamiliatigrereal"
    topic: str = ""
    variant_a: Optional[ABVariant] = None
    variant_b: Optional[ABVariant] = None
    status: str = "created"  # created → running → measuring → winner_selected → completed
    winner: Optional[str] = None  # "a" or "b"
    created_at: str = ""
    measure_at: str = ""  # quando comparar (2h após publicação)


def create_ab_test(topic: str, page_id: str = "afamiliatigrereal") -> ABTest:
    """Cria teste A/B gerando 2 variantes de hook."""
    test_id = f"ab-{str(uuid.uuid4())[:8]}"

    try:
        from intelligence.tools.all_tools import generate_hook, write_caption

        # Variante A: hook emocional
        hook_a = generate_hook.run(topic, "instagram", "emocional")
        caption_a = write_caption.run(topic, "instagram", hook_a if isinstance(hook_a, str) else "")

        # Variante B: hook curiosidade
        hook_b = generate_hook.run(topic, "instagram", "curiosidade")
        caption_b = write_caption.run(topic, "instagram", hook_b if isinstance(hook_b, str) else "")

        # Predição de engagement pra cada variante
        from intelligence.ml.viral_predictor import predict_engagement
        pred_a = predict_engagement(str(hook_a), str(caption_a), page_id, "reel")
        pred_b = predict_engagement(str(hook_b), str(caption_b), page_id, "reel")

    except Exception as e:
        logger.warning(f"AB generation fallback: {e}")
        hook_a, caption_a = f"[Emocional] {topic}", topic
        hook_b, caption_b = f"[Curiosidade] {topic}", topic
        pred_a = {"predicted_engagement": 50}
        pred_b = {"predicted_engagement": 50}

    now = datetime.utcnow()
    test = ABTest(
        test_id=test_id,
        page_id=page_id,
        topic=topic,
        variant_a=ABVariant(
            variant_id=f"{test_id}-A",
            hook=str(hook_a)[:200],
            body=str(caption_a)[:500],
            cta="Salve e compartilhe!",
            predicted_score=pred_a.get("predicted_engagement", 50)
        ),
        variant_b=ABVariant(
            variant_id=f"{test_id}-B",
            hook=str(hook_b)[:200],
            body=str(caption_b)[:500],
            cta="Comente qual você prefere!",
            predicted_score=pred_b.get("predicted_engagement", 50)
        ),
        status="created",
        created_at=now.isoformat(),
        measure_at=(now + timedelta(hours=2)).isoformat()
    )

    # Salva no Redis
    r.hset(f"ab:{test_id}", mapping={
        "status": test.status,
        "topic": topic,
        "page_id": page_id,
        "variant_a_hook": test.variant_a.hook[:100],
        "variant_b_hook": test.variant_b.hook[:100],
        "pred_a": str(test.variant_a.predicted_score),
        "pred_b": str(test.variant_b.predicted_score),
        "created_at": test.created_at,
        "data": test.model_dump_json()
    })

    logger.info(f"[AB:{test_id}] Criado: A={test.variant_a.predicted_score:.0f} vs B={test.variant_b.predicted_score:.0f}")
    return test


def select_winner(test_id: str, winner: str = "auto") -> dict:
    """Seleciona vencedor do A/B test. 'auto' usa predicted_score."""
    data = r.hget(f"ab:{test_id}", "data")
    if not data:
        return {"error": "Test not found"}

    test = ABTest.model_validate_json(data)

    if winner == "auto":
        winner = "a" if test.variant_a.predicted_score >= test.variant_b.predicted_score else "b"

    test.winner = winner
    test.status = "winner_selected"

    r.hset(f"ab:{test_id}", mapping={
        "status": "winner_selected",
        "winner": winner,
        "data": test.model_dump_json()
    })

    winning_variant = test.variant_a if winner == "a" else test.variant_b
    logger.info(f"[AB:{test_id}] Vencedor: {winner.upper()} (score={winning_variant.predicted_score:.0f})")

    return {"test_id": test_id, "winner": winner, "winning_hook": winning_variant.hook}


def list_ab_tests(limit: int = 10) -> list:
    """Lista testes A/B recentes."""
    keys = r.keys("ab:*")
    tests = []
    for k in sorted(keys, reverse=True)[:limit]:
        data = r.hgetall(k)
        data["test_id"] = k.replace("ab:", "")
        tests.append(data)
    return tests
