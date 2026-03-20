"""Publisher OS — Skill: project_manager
Monitora prazos, jobs atrasados, skills degradadas, slots vazios no calendário.
"""
import os
import json
import logging
import redis as r_lib
from typing import Dict, Any, List

from litellm import completion
from core.policy_engine import get_engine

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")
REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")


def _query_db(sql: str, params=None) -> List[dict]:
    try:
        from core.db import query
        return query(sql, params) or []
    except Exception as e:
        logger.warning(f"DB: {e}")
        return []


def _get_redis():
    return r_lib.from_url(REDIS_URL, decode_responses=True)


class ProjectManager:
    def __init__(self):
        self.engine = get_engine()

    def check(self) -> Dict[str, Any]:
        # 1. Jobs pendentes há mais de 30 min
        overdue = _query_db(
            """SELECT id::text, type, topic, status,
                      EXTRACT(EPOCH FROM (now() - created_at))/60 AS minutes_waiting
               FROM jobs
               WHERE status = 'pending'
                 AND created_at < now() - interval '30 minutes'
               ORDER BY created_at ASC
               LIMIT 10"""
        )

        # 2. Jobs falhados sem retry (failed há mais de 10 min)
        failed_no_retry = _query_db(
            """SELECT id::text, type, topic, finished_at::text
               FROM jobs
               WHERE status = 'failed'
                 AND (finished_at IS NULL OR finished_at > now() - interval '24 hours')
               ORDER BY finished_at DESC NULLS FIRST
               LIMIT 10"""
        )

        # 3. Slots vazios no calendário hoje/amanhã
        empty_slots = _query_db(
            """SELECT COUNT(*) as cnt
               FROM editorial_calendar
               WHERE date >= current_date
                 AND date <= current_date + interval '2 days'
                 AND (topic IS NULL OR topic = '')"""
        )
        empty_count = int((empty_slots[0].get("cnt") or 0) if empty_slots else 0)

        # 4. Skills degradadas via Redis healthcheck keys
        degraded_skills = []
        try:
            rc = _get_redis()
            for key in rc.keys("publisher:skill:health:*"):
                health = rc.get(key)
                if health == "red":
                    skill_name = key.replace("publisher:skill:health:", "")
                    degraded_skills.append(skill_name)
        except Exception as e:
            logger.warning(f"Redis health check: {e}")

        # 5. Build summary for LLM
        model = self.engine.choose_model("resumo")
        context = f"""Status atual da fábrica de conteúdo Publisher OS:
- Jobs pendentes há +30min: {len(overdue)} ({[j.get('type') for j in overdue[:3]]})
- Jobs falhados sem retry: {len(failed_no_retry)}
- Skills degradadas: {degraded_skills or 'nenhuma'}
- Slots vazios no calendário (próximos 2 dias): {empty_count}"""

        recommendations = []
        try:
            response = completion(
                model=f"openai/{model}",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Você é um Project Manager de agência digital. Seja direto e prático. Responda em JSON."},
                    {"role": "user", "content": f"""{context}

Gere recomendações em JSON:
{{
  "status_geral": "verde | amarelo | vermelho",
  "resumo": "2-3 frases resumindo a situação",
  "recommendations": ["ação 1", "ação 2", "ação 3"],
  "prioridade": "o que fazer AGORA"
}}"""},
                ],
                response_format={"type": "json_object"},
                max_tokens=500,
            )
            ai_data = json.loads(response.choices[0].message.content.strip())
            recommendations = ai_data.get("recommendations", [])
            status_geral = ai_data.get("status_geral", "verde")
            resumo = ai_data.get("resumo", "Sem alertas críticos.")
            prioridade = ai_data.get("prioridade", "")
        except Exception as e:
            logger.warning(f"PM AI summary: {e}")
            status_geral = "amarelo" if (overdue or failed_no_retry) else "verde"
            resumo = f"{len(overdue)} jobs atrasados, {len(failed_no_retry)} falhados."
            prioridade = "Verificar jobs atrasados" if overdue else "Sistema estável"

        result = {
            "success": True,
            "status_geral": status_geral,
            "resumo": resumo,
            "prioridade": prioridade,
            "overdue_jobs": [dict(j) for j in overdue],
            "failed_no_retry": [dict(j) for j in failed_no_retry],
            "degraded_skills": degraded_skills,
            "empty_calendar_slots": empty_count,
            "recommendations": recommendations,
        }

        # Cache no Redis por 15 min
        try:
            rc = _get_redis()
            rc.setex("publisher:pm:last_status", 900, json.dumps(result))
        except Exception:
            pass

        return result
