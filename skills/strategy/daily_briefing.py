"""Publisher OS — Daily Briefing: resume operacoes das ultimas 24h."""
import os
import json
import logging
from datetime import datetime

from litellm import completion

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")


def _query_db(sql, params=None):
    try:
        from core.db import query
        return query(sql, params) or []
    except Exception as e:
        logger.warning(f"DB query failed: {e}")
        return []


def _redis_stats():
    try:
        import redis as r
        rc = r.from_url(os.environ.get("REDIS_URL", "redis://redis:6379"), decode_responses=True)
        pending = rc.llen("publisher:jobs")
        total = len(rc.keys("publisher:job:*"))
        # Count by status
        processing = 0
        failed = 0
        done = 0
        for k in rc.keys("publisher:job:*"):
            s = rc.hget(k, "status")
            if s == "processing":
                processing += 1
            elif s == "failed":
                failed += 1
            elif s == "done":
                done += 1
        return {"pending": pending, "processing": processing, "done": done, "failed": failed, "total": total}
    except Exception as e:
        logger.warning(f"Redis stats failed: {e}")
        return {"pending": 0, "processing": 0, "done": 0, "failed": 0, "total": 0}


class DailyBriefing:
    def generate(self) -> dict:
        # 1. Stats from Supabase
        jobs_24h = _query_db(
            "SELECT type, status, topic FROM jobs WHERE created_at > now() - interval '24 hours' ORDER BY created_at DESC LIMIT 20"
        )
        outputs_24h = _query_db(
            "SELECT count(*) as cnt FROM outputs WHERE created_at > now() - interval '24 hours'"
        )
        output_count = outputs_24h[0]["cnt"] if outputs_24h else 0

        # 2. Redis stats
        redis_stats = _redis_stats()

        # 3. Build context
        job_summary = []
        type_counts = {}
        status_counts = {}
        for j in jobs_24h:
            t = j.get("type", "unknown")
            s = j.get("status", "unknown")
            type_counts[t] = type_counts.get(t, 0) + 1
            status_counts[s] = status_counts.get(s, 0) + 1
            job_summary.append(f"{t}: {j.get('topic','')} [{s}]")

        context = f"""Dados das ultimas 24h:
- Jobs criados: {len(jobs_24h)}
- Por tipo: {json.dumps(type_counts, ensure_ascii=False)}
- Por status: {json.dumps(status_counts, ensure_ascii=False)}
- Outputs gerados: {output_count}
- Fila Redis: {redis_stats['pending']} pending, {redis_stats['processing']} processing
- Jobs failed: {redis_stats['failed']}
- Jobs done: {redis_stats['done']}
- Detalhes: {'; '.join(job_summary[:10])}
Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}"""

        # 4. LLM briefing
        try:
            resp = completion(
                model="openai/local-fast",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Voce e o JARVIS, assistente de producao de conteudo. Gere um briefing matinal de 200 palavras com 5 bullets sobre: jobs realizados, outputs prontos, gargalos, sugestoes pro dia. Tom: direto, pratico, motivacional. PT-BR."},
                    {"role": "user", "content": context},
                ],
                max_tokens=500,
            )
            briefing_text = resp.choices[0].message.content.strip()
        except Exception as e:
            briefing_text = f"Briefing indisponivel: {e}"

        return {
            "briefing": briefing_text,
            "stats": {
                "jobs_24h": len(jobs_24h),
                "outputs_24h": output_count,
                "pending": redis_stats["pending"],
                "processing": redis_stats["processing"],
                "done": redis_stats["done"],
                "failed": redis_stats["failed"],
            },
            "generated_at": datetime.now().isoformat(),
        }
