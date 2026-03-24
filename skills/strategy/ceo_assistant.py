"""Publisher OS — Skill: ceo_assistant
Resumo proativo diário: briefing + PM + trends em uma resposta unificada pra o CEO.
"""
import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, List

from litellm import completion
from core.policy_engine import get_engine

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")


def _query_db(sql: str, params=None) -> List[dict]:
    try:
        from core.db import query
        return query(sql, params) or []
    except Exception as e:
        logger.warning(f"DB: {e}")
        return []


def _table_exists(table_name: str) -> bool:
    rows = _query_db(
        """SELECT EXISTS (
               SELECT 1
               FROM information_schema.tables
               WHERE table_schema = 'public' AND table_name = %s
           ) AS exists""",
        (table_name,),
    )
    return bool(rows and rows[0].get("exists"))


class CeoAssistant:
    def __init__(self):
        self.engine = get_engine()

    def briefing(self, ceo_name: str = "Tigrão") -> Dict[str, Any]:
        # 1. Jobs das últimas 24h
        jobs_24h = _query_db(
            """SELECT type, status, topic, estimated_cost
               FROM jobs
               WHERE created_at > now() - interval '24 hours'
               ORDER BY created_at DESC"""
        )

        # 2. Outputs gerados hoje
        outputs_today = _query_db(
            "SELECT COUNT(*) as cnt FROM outputs WHERE created_at > now() - interval '24 hours'"
        )
        output_count = int((outputs_today[0].get("cnt") or 0) if outputs_today else 0)

        # 3. Custo acumulado hoje
        costs_today = _query_db(
            "SELECT COALESCE(SUM(cost_usd), 0) as total FROM llm_costs WHERE created_at > now() - interval '24 hours'"
        )
        cost_total = float((costs_today[0].get("total") or 0) if costs_today else 0)

        # 4. Calendar slots hoje
        calendar_today = _query_db(
            """SELECT topic, platform, status, scheduled_time::text
               FROM editorial_calendar
               WHERE date = current_date
               ORDER BY scheduled_time ASC"""
        )
        empty_today = sum(1 for c in calendar_today if not c.get("topic"))

        # 5. Trends ativos (últimos do Redis/DB)
        if _table_exists("trend_signals"):
            trends = _query_db(
                """SELECT trend_name, score, platform
                   FROM trend_signals
                   WHERE detected_at > now() - interval '48 hours'
                   ORDER BY score DESC LIMIT 5"""
            )
        else:
            trends = _query_db(
                """SELECT termo AS trend_name,
                          COALESCE(relevancia, 0) AS score,
                          plataforma AS platform
                   FROM trends
                   WHERE detected_at > now() - interval '48 hours'
                   ORDER BY relevancia DESC NULLS LAST, detected_at DESC
                   LIMIT 5"""
            )

        # 6. PM status (rápido)
        try:
            import redis as r_lib
            rc = r_lib.from_url(os.environ.get("REDIS_URL", "redis://redis:6379"), decode_responses=True)
            pm_cached = rc.get("publisher:pm:last_status")
            pm_data = json.loads(pm_cached) if pm_cached else {}
        except Exception:
            pm_data = {}

        # Compute stats
        done_count = sum(1 for j in jobs_24h if j.get("status") in ("done", "needs_review"))
        failed_count = sum(1 for j in jobs_24h if j.get("status") == "failed")
        total_jobs = len(jobs_24h)

        # Budget %
        try:
            if _table_exists("system_config"):
                budget_config = _query_db(
                    "SELECT value FROM system_config WHERE key = 'daily_budget_usd' LIMIT 1"
                )
                daily_budget = float((budget_config[0].get("value") or 1.0) if budget_config else 1.0)
            else:
                daily_budget = float(os.environ.get("DAILY_BUDGET_USD", "1.0"))
        except Exception:
            daily_budget = 1.0
        budget_pct = min(100, round((cost_total / max(daily_budget, 0.001)) * 100))

        # 7. Generate greeting with Qwen
        hora = datetime.now().hour
        saudacao = "Bom dia" if hora < 12 else ("Boa tarde" if hora < 18 else "Boa noite")

        context = f"""Dados do Publisher OS — {datetime.now().strftime('%d/%m/%Y %H:%M')}:
- Jobs nas últimas 24h: {total_jobs} total ({done_count} concluídos, {failed_count} falhados)
- Outputs gerados: {output_count}
- Budget consumido: ${cost_total:.4f} ({budget_pct}% do budget diário)
- Calendário hoje: {len(calendar_today)} slots ({empty_today} vazios)
- Trends ativos: {[t.get('trend_name') for t in trends[:3]]}
- Alertas PM: {pm_data.get('resumo', 'sem alertas')}
- Jobs atrasados: {len(pm_data.get('overdue_jobs', []))}"""

        model = self.engine.choose_model("resumo")
        try:
            response = completion(
                model=f"openai/{model}",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": f"Você é o assistente executivo de {ceo_name}, CEO de uma agência de conteúdo digital focada em turismo e família. Seja proativo, direto e útil. Use emojis com moderação. Responda em JSON."},
                    {"role": "user", "content": f"""{context}

Gere o briefing executivo em JSON:
{{
  "greeting": "{saudacao}, {ceo_name}! [saudação personalizada 1 frase]",
  "summary": "resumo executivo das últimas 24h em 2-3 frases",
  "stats": {{
    "jobs_total": {total_jobs},
    "jobs_done": {done_count},
    "jobs_failed": {failed_count},
    "outputs": {output_count},
    "budget_pct": {budget_pct},
    "cost_usd": {cost_total:.4f}
  }},
  "highlights": ["ponto positivo 1", "ponto positivo 2"],
  "alerts": ["alerta 1 se houver"],
  "recommendations": [
    "recomendação específica 1 baseada nos dados",
    "recomendação específica 2",
    "recomendação específica 3"
  ],
  "priority_actions": [
    {{"action": "ação prioritária", "reason": "por quê agora", "estimated_time": "X min"}}
  ],
  "today_plan": "sugestão de plano para hoje em 2 frases"
}}"""},
                ],
                response_format={"type": "json_object"},
                max_tokens=1000,
            )
            data = json.loads(response.choices[0].message.content.strip())
            return {"success": True, **data}
        except Exception as e:
            logger.error(f"CeoAssistant error: {e}")
            return {
                "success": True,
                "greeting": f"{saudacao}, {ceo_name}!",
                "summary": f"Ontem: {done_count} jobs concluídos, {failed_count} falharam. Budget em {budget_pct}%.",
                "stats": {
                    "jobs_total": total_jobs,
                    "jobs_done": done_count,
                    "jobs_failed": failed_count,
                    "outputs": output_count,
                    "budget_pct": budget_pct,
                    "cost_usd": cost_total,
                },
                "highlights": [],
                "alerts": [],
                "recommendations": ["Verificar jobs falhados", "Preencher calendário", "Checar trends"],
                "priority_actions": [],
                "today_plan": f"{len(calendar_today)} conteúdos planejados para hoje.",
            }
