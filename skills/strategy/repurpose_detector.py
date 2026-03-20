"""Publisher OS — Repurpose Detector: detecta outputs que nunca foram reutilizados."""
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def _query_db(sql, params=None):
    try:
        from core.db import query
        return query(sql, params) or []
    except Exception as e:
        logger.warning(f"DB query failed: {e}")
        return []


FORMAT_MAP = {
    "video": ["carrossel", "thread", "shorts"],
    "short": ["carrossel", "thread"],
    "mp4": ["carrossel", "thread", "shorts"],
    "mov": ["carrossel", "thread"],
}

MOCK_SUGGESTIONS = [
    {
        "output_id": "mock-001",
        "original_type": "video",
        "file_path": "/app/storage/outputs/sample.mp4",
        "topic": "Dicas de viagem nordeste",
        "suggested_formats": ["carrossel", "thread"],
        "age_days": 5,
    },
    {
        "output_id": "mock-002",
        "original_type": "short",
        "file_path": "/app/storage/outputs/short_bahia.mp4",
        "topic": "Pousada em Morro de Sao Paulo",
        "suggested_formats": ["carrossel"],
        "age_days": 3,
    },
]


class RepurposeDetector:
    def run(self) -> dict:
        # Busca outputs de video/short
        rows = _query_db(
            """SELECT id::text, job_id::text, type, platform, file_path, created_at::text
               FROM outputs
               WHERE type IN ('video', 'short', 'mp4', 'mov')
               ORDER BY created_at DESC
               LIMIT 30"""
        )

        if not rows:
            return {"suggestions": MOCK_SUGGESTIONS, "total": len(MOCK_SUGGESTIONS), "source": "mock"}

        # Busca todos os outputs existentes por job para detectar derivados
        existing_jobs = {r.get("job_id") for r in rows if r.get("job_id")}
        derived_jobs = set()
        if existing_jobs:
            try:
                derived = _query_db(
                    """SELECT DISTINCT job_id::text FROM outputs
                       WHERE type IN ('image', 'carousel', 'text', 'png')
                       AND job_id = ANY(%s::uuid[])""",
                    (list(existing_jobs),)
                )
                derived_jobs = {r.get("job_id") for r in (derived or [])}
            except Exception:
                pass

        suggestions = []
        now = datetime.utcnow()
        for row in rows:
            job_id = row.get("job_id")
            # Pula se já tem derivados
            if job_id and job_id in derived_jobs:
                continue

            ftype = row.get("type", "video")
            suggested = FORMAT_MAP.get(ftype, ["carrossel"])

            # Calcula idade
            age_days = 0
            try:
                created = datetime.fromisoformat(row["created_at"].replace("Z", ""))
                age_days = (now - created).days
            except Exception:
                pass

            # Extrai tópico do file_path
            fp = row.get("file_path", "")
            topic = fp.rsplit("/", 1)[-1].rsplit(".", 1)[0].replace("_", " ") if fp else "conteudo"

            suggestions.append({
                "output_id": row["id"],
                "original_type": ftype,
                "file_path": fp,
                "topic": topic,
                "suggested_formats": suggested,
                "age_days": age_days,
            })

        # Ordena por mais antigo sem reuso
        suggestions.sort(key=lambda x: x["age_days"], reverse=True)

        return {"suggestions": suggestions[:10], "total": len(suggestions), "source": "supabase"}
