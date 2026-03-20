"""Publisher OS — Skill: ad_booster
Analisa performance orgânica e recomenda posts para impulsionar (Meta Ads fase 2).
"""
import os
import json
import logging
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


class AdBooster:
    def __init__(self):
        self.engine = get_engine()

    def recommendations(self, lookback_hours: int = 24) -> Dict[str, Any]:
        # Top posts por engagement nas últimas 24h
        top_posts = _query_db(
            """SELECT
                 cm.id::text as metric_id,
                 cm.post_id::text,
                 cm.platform,
                 cm.views,
                 cm.likes,
                 cm.comments,
                 cm.shares,
                 cm.engagement_rate,
                 cm.measured_at::text,
                 o.file_path as url,
                 o.type as content_type,
                 j.topic
               FROM content_metrics cm
               LEFT JOIN outputs o ON cm.post_id::text = o.id::text
               LEFT JOIN jobs j ON o.job_id::text = j.id::text
               WHERE cm.measured_at > now() - interval %s
               ORDER BY cm.engagement_rate DESC
               LIMIT 10""",
            (f"{lookback_hours} hours",),
        )

        if not top_posts:
            # Fallback: busca qualquer métrica recente
            top_posts = _query_db(
                """SELECT id::text as metric_id, post_id::text, platform,
                          views, likes, comments, shares, engagement_rate, measured_at::text
                   FROM content_metrics
                   ORDER BY engagement_rate DESC
                   LIMIT 5"""
            )

        if not top_posts:
            return {
                "success": True,
                "message": "Sem dados de performance disponíveis. Publique conteúdo e aguarde métricas.",
                "top_posts": [],
                "suggested_budget": 0,
                "audience_targeting": {},
                "duration_days": 0,
            }

        # Prepara dados para o LLM
        posts_summary = []
        for p in top_posts[:5]:
            posts_summary.append({
                "post_id": p.get("post_id", ""),
                "platform": p.get("platform", ""),
                "topic": p.get("topic", ""),
                "views": p.get("views", 0),
                "engagement_rate": float(p.get("engagement_rate") or 0),
                "content_type": p.get("content_type", ""),
            })

        model = self.engine.choose_model("resumo")
        prompt = f"""Você é um especialista em Meta Ads e mídia paga para criadores de conteúdo.

Top 5 posts com melhor performance orgânica:
{json.dumps(posts_summary, indent=2, ensure_ascii=False)}

Recomende quais impulsionar em JSON:
{{
  "top_posts": [
    {{
      "post_id": "id do post",
      "platform": "instagram|facebook",
      "topic": "tema do post",
      "engagement_rate": 0.00,
      "recommendation": "por que impulsionar esse",
      "expected_reach_multiplier": 5
    }}
  ],
  "best_pick": {{
    "post_id": "o melhor post para impulsionar",
    "reason": "motivo específico"
  }},
  "suggested_budget": 50,
  "budget_currency": "BRL",
  "audience_targeting": {{
    "age_range": "25-45",
    "interests": ["viagem", "família", "turismo nordeste"],
    "location": "Brasil",
    "gender": "todos"
  }},
  "duration_days": 3,
  "expected_results": {{
    "reach": 15000,
    "clicks": 500,
    "cost_per_click": 0.10
  }},
  "meta_ads_note": "Lembre que a integração real com Meta Ads API requer configuração do Facebook App"
}}"""

        try:
            response = completion(
                model=f"openai/{model}",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Você é especialista em mídia paga. Responda APENAS JSON."},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                max_tokens=800,
            )
            data = json.loads(response.choices[0].message.content.strip())
            return {"success": True, "raw_metrics": [dict(p) for p in top_posts[:5]], **data}
        except Exception as e:
            logger.error(f"AdBooster LLM error: {e}")
            return {
                "success": True,
                "top_posts": [dict(p) for p in top_posts[:3]],
                "suggested_budget": 50,
                "audience_targeting": {"age_range": "25-44", "interests": ["viagem", "família"]},
                "duration_days": 3,
                "note": f"LLM unavailable: {str(e)[:100]}",
            }
