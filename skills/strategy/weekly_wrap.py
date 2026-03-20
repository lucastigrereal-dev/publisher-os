"""Publisher OS — Weekly Wrap: resumo semanal de produção com brief Qwen."""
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
        logger.warning(f"DB: {e}")
        return []


class WeeklyWrap:
    def generate(self) -> dict:
        # Stats da semana
        jobs = _query_db(
            """SELECT type, status, topic FROM jobs
               WHERE created_at > now() - interval '7 days'"""
        )
        outputs = _query_db(
            """SELECT COUNT(*) as cnt FROM outputs
               WHERE created_at > now() - interval '7 days'"""
        )
        costs = _query_db(
            """SELECT SUM(cost_usd) as total FROM llm_costs
               WHERE created_at > now() - interval '7 days'"""
        )
        top_post = _query_db(
            """SELECT post_type, page_name, views, engagement_rate
               FROM content_metrics
               ORDER BY views DESC LIMIT 1"""
        )

        job_count = len(jobs)
        output_count = int((outputs[0].get("cnt") or 0) if outputs else 0)
        cost_total = float((costs[0].get("total") or 0) if costs else 0)
        top = top_post[0] if top_post else {}

        status_counts = {}
        type_counts = {}
        for j in jobs:
            s = j.get("status", "unknown")
            t = j.get("type", "unknown")
            status_counts[s] = status_counts.get(s, 0) + 1
            type_counts[t] = type_counts.get(t, 0) + 1

        week_num = datetime.now().isocalendar()[1]

        context = f"""Semana {week_num} do Publisher OS JARVIS:
- Jobs criados: {job_count}
- Por tipo: {json.dumps(type_counts, ensure_ascii=False)}
- Por status: {json.dumps(status_counts, ensure_ascii=False)}
- Outputs gerados: {output_count}
- Custo total LLM: US${cost_total:.4f}
- Top post: {top.get('page_name','—')} | {top.get('views',0)} views | {top.get('engagement_rate',0):.1f}% eng"""

        try:
            resp = completion(
                model="openai/local-fast",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Voce e o JARVIS. Gere um resumo semanal em 100 palavras com: conquistas, numeros chave, e 1 desafio pro proximo ciclo. Tom: motivacional, direto. PT-BR. Use numeros especificos."},
                    {"role": "user", "content": context},
                ],
                max_tokens=250,
            )
            summary = resp.choices[0].message.content.strip()
        except Exception as e:
            summary = f"Semana {week_num}: {job_count} jobs, {output_count} outputs gerados."

        return {
            "summary": summary,
            "stats": {
                "jobs": job_count,
                "outputs": output_count,
                "cost_usd": round(cost_total, 4),
                "done": status_counts.get("done", 0),
                "failed": status_counts.get("failed", 0),
                "top_post": f"{top.get('page_name','—')} · {top.get('views',0)} views" if top else None,
            },
            "week_number": week_num,
            "generated_at": datetime.now().isoformat(),
        }
