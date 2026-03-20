"""Publisher OS — Caption Optimizer: otimiza legenda baseado em padrões de sucesso."""
import os
import json
import logging

from litellm import completion

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

PLATFORM_LIMITS = {
    "instagram": 2200,
    "tiktok": 300,
    "twitter": 280,
    "threads": 500,
    "youtube": 500,
}

PLATFORM_HASHTAG_COUNTS = {
    "instagram": "5-10",
    "tiktok": "3-5",
    "twitter": "1-2",
    "threads": "2-4",
    "youtube": "3-5",
}


def _query_db(sql, params=None):
    try:
        from core.db import query
        return query(sql, params) or []
    except Exception as e:
        logger.warning(f"DB: {e}")
        return []


def _get_top_patterns(platform: str) -> dict:
    rows = _query_db(
        """SELECT cm.post_type, vh.text, cm.engagement_rate
           FROM content_metrics cm
           LEFT JOIN viral_hooks vh ON vh.platform = cm.platform
           WHERE cm.platform = %s AND cm.engagement_rate > 4.0
           ORDER BY cm.engagement_rate DESC LIMIT 10""",
        (platform,)
    )
    if not rows:
        return {
            "avg_length": 150,
            "top_ctas": ["Curte e compartilha!", "Salva pra não esquecer!"],
            "hashtag_count": PLATFORM_HASHTAG_COUNTS.get(platform, "5"),
            "top_hooks": ["Você sabia que...", "Nunca mais faça isso:", "O segredo que ninguém conta:"],
        }
    hooks = [r.get("text", "") for r in rows if r.get("text")]
    return {
        "avg_length": 150,
        "top_ctas": ["Curte e compartilha!", "Salva pra não esquecer!", "Marca um amigo!"],
        "hashtag_count": PLATFORM_HASHTAG_COUNTS.get(platform, "5"),
        "top_hooks": hooks[:3] or ["Confira!", "Dica incrível:", "Vem ver isso:"],
    }


class CaptionOptimizer:
    def optimize(self, text: str, platform: str = "instagram") -> dict:
        patterns = _get_top_patterns(platform)
        char_limit = PLATFORM_LIMITS.get(platform, 2200)

        prompt = f"""Otimize esta legenda para {platform}. Regras:
- Máximo {char_limit} caracteres
- {patterns['hashtag_count']} hashtags relevantes (viagem, família, turismo brasileiro)
- Use hooks como: {', '.join(patterns['top_hooks'][:2])}
- Adicione CTA como: {patterns['top_ctas'][0]}
- Tom: positivo, familiar, inspiracional
- PT-BR natural

Retorne JSON: {{"optimized_text": "...", "changes": ["lista de mudanças aplicadas"]}}
Retorne APENAS o JSON, sem markdown."""

        try:
            resp = completion(
                model="openai/local-fast",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Voce e especialista em copywriting para redes sociais brasileiras de viagem/familia. Retorne apenas JSON valido."},
                    {"role": "user", "content": f"Texto original:\n{text[:1000]}\n\n{prompt}"},
                ],
                max_tokens=600,
            )
            raw = resp.choices[0].message.content.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            result = json.loads(raw)
            return {
                "optimized_text": result.get("optimized_text", text),
                "changes": result.get("changes", []),
                "platform": platform,
                "char_count": len(result.get("optimized_text", text)),
            }
        except Exception as e:
            logger.warning(f"caption_optimizer LLM: {e}")
            return {
                "optimized_text": text,
                "changes": ["Otimizacao LLM indisponivel"],
                "platform": platform,
                "char_count": len(text),
            }
