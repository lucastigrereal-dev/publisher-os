"""
Idempotency middleware — evita crews duplicadas se request repetir.
Header: X-Idempotency-Key
"""
import redis
from fastapi import Request, HTTPException
import logging

logger = logging.getLogger(__name__)
r = redis.Redis(host="redis", port=6379, decode_responses=True)

IDEMPOTENCY_TTL = 3600  # 1 hora


async def check_idempotency(request: Request) -> str:
    """Verifica se request já foi processado. Retorna key se novo."""
    key = request.headers.get("X-Idempotency-Key")
    if not key:
        return ""  # Sem key, processa normal

    redis_key = f"idempotency:{key}"
    existing = r.get(redis_key)

    if existing:
        logger.info(f"[IDEMPOTENCY] Request duplicado: {key}")
        raise HTTPException(
            status_code=409,
            detail={"error": "Duplicate request", "idempotency_key": key, "previous_result": existing}
        )

    return key


def mark_processed(key: str, result: str):
    """Marca request como processado."""
    if key:
        r.setex(f"idempotency:{key}", IDEMPOTENCY_TTL, result)
