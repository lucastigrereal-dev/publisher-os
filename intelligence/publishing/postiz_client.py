"""
Postiz integration — publicação multi-plataforma.
Publica em 6 páginas IG + TikTok + Threads via Postiz API.
NOTA: Postiz precisa estar rodando (docker container separado, porta 5000).
Se Postiz não estiver ativo, salva como "ready_to_publish" no Supabase.
"""
import httpx
import json
import logging
import os
from typing import Optional
from datetime import datetime

logger = logging.getLogger("postiz")

POSTIZ_URL = os.getenv("POSTIZ_URL", "http://localhost:5000")

async def check_postiz() -> bool:
    """Verifica se Postiz está rodando."""
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            r = await client.get(f"{POSTIZ_URL}/api/health")
            return r.status_code == 200
    except:
        return False


async def publish_to_postiz(
    content: str,
    media_urls: list = None,
    platforms: list = None,
    schedule_time: str = None,
    page_id: str = "afamiliatigrereal"
) -> dict:
    """Publica conteúdo via Postiz API."""
    if platforms is None:
        platforms = ["instagram", "tiktok", "threads"]

    is_active = await check_postiz()

    if not is_active:
        logger.info("[POSTIZ] Não ativo — salvando como ready_to_publish")
        return await _save_for_later(content, media_urls, platforms, schedule_time, page_id)

    try:
        payload = {
            "content": content,
            "platforms": platforms,
            "media": media_urls or [],
            "scheduledAt": schedule_time,
            "metadata": {"page_id": page_id, "source": "jarvis"}
        }

        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(f"{POSTIZ_URL}/api/posts", json=payload)
            if r.status_code in (200, 201):
                data = r.json()
                logger.info(f"[POSTIZ] Publicado em {platforms}: {data.get('id', 'ok')}")
                return {"status": "published", "postiz_id": data.get("id"), "platforms": platforms}
            else:
                logger.warning(f"[POSTIZ] Erro {r.status_code}: {r.text[:200]}")
                return await _save_for_later(content, media_urls, platforms, schedule_time, page_id)
    except Exception as e:
        logger.error(f"[POSTIZ] Falha: {e}")
        return await _save_for_later(content, media_urls, platforms, schedule_time, page_id)


async def _save_for_later(content, media_urls, platforms, schedule_time, page_id) -> dict:
    """Salva no Redis como ready_to_publish pra quando Postiz estiver ativo."""
    import redis
    import uuid
    r = redis.Redis(host="redis", port=6379, decode_responses=True)
    pub_id = f"pub-{str(uuid.uuid4())[:8]}"
    r.hset(f"publish_queue:{pub_id}", mapping={
        "content": content[:2000],
        "platforms": json.dumps(platforms),
        "page_id": page_id,
        "schedule_time": schedule_time or "",
        "status": "ready_to_publish",
        "created_at": datetime.utcnow().isoformat()
    })
    return {"status": "queued_for_publish", "id": pub_id, "platforms": platforms, "note": "Postiz não ativo, salvo na fila"}


async def get_publish_queue() -> list:
    """Lista conteúdos prontos pra publicar."""
    import redis
    r = redis.Redis(host="redis", port=6379, decode_responses=True)
    keys = r.keys("publish_queue:*")
    queue = []
    for k in keys[:20]:
        data = r.hgetall(k)
        data["id"] = k.replace("publish_queue:", "")
        queue.append(data)
    return queue
