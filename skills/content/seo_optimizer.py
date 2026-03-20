"""Publisher OS — Skill: seo_optimizer
Otimiza hashtags, SEO, meta e CTAs por plataforma.
"""
import os
import json
import logging
from typing import Dict, Any

from litellm import completion
from core.policy_engine import get_engine

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

PLATFORM_RULES = {
    "instagram": {
        "hashtags": "5-10 hashtags (mix: 3 populares +1M, 4 médias 100K-1M, 3 nicho <100K)",
        "caption_len": "150-300 chars",
        "emojis": "moderado, 3-5 por legenda",
        "cta": "obrigatório no final: salva, comenta, segue",
        "title_len": "não tem título separado",
    },
    "youtube": {
        "hashtags": "15 tags separadas por vírgula (não no título)",
        "caption_len": "descrição 400-600 chars com keyword no primeiro parágrafo",
        "emojis": "mínimo",
        "cta": "inscreva-se + link na descrição",
        "title_len": "60 chars máximo, keyword nos primeiros 40 chars",
    },
    "tiktok": {
        "hashtags": "3-5 hashtags trending (#fyp #viral obrigatórios)",
        "caption_len": "caption curta 50-100 chars",
        "emojis": "abundante",
        "cta": "siga para mais, link na bio",
        "title_len": "30 chars, hook nos primeiros 3 segundos",
    },
    "threads": {
        "hashtags": "0-1 hashtag máximo, tom conversacional",
        "caption_len": "150-280 chars",
        "emojis": "moderado",
        "cta": "pergunta aberta no final",
        "title_len": "sem título separado",
    },
    "facebook": {
        "hashtags": "2-3 hashtags no máximo",
        "caption_len": "300-500 chars",
        "emojis": "moderado",
        "cta": "compartilhe com quem ama viajar",
        "title_len": "50 chars",
    },
}


class SeoOptimizer:
    def __init__(self):
        self.engine = get_engine()

    def optimize(
        self,
        text: str,
        platform: str = "instagram",
        topic: str = "",
        brand_name: str = "Família Tigre",
    ) -> Dict[str, Any]:
        rules = PLATFORM_RULES.get(platform.lower(), PLATFORM_RULES["instagram"])
        model = self.engine.choose_model("hashtag")

        prompt = f"""Você é especialista em SEO para redes sociais, focado em turismo e lifestyle brasileiro.

PLATAFORMA: {platform}
TEMA: {topic}
MARCA: {brand_name}
TEXTO ORIGINAL:
"{text}"

REGRAS PARA {platform.upper()}:
- Hashtags: {rules['hashtags']}
- Tamanho: {rules['caption_len']}
- Emojis: {rules['emojis']}
- CTA: {rules['cta']}
- Título: {rules['title_len']}

Otimize em JSON:
{{
  "optimized_text": "texto completo otimizado com emojis, hashtags e CTA integrados naturalmente",
  "title": "título SEO (YouTube) ou hook de abertura (outras plataformas)",
  "hashtags": ["hashtag1", "hashtag2"],
  "hashtags_explanation": "por que essas hashtags",
  "seo_score": 85,
  "seo_score_breakdown": {{
    "keyword_usage": 0,
    "hashtag_quality": 0,
    "cta_presence": 0,
    "length_optimal": 0,
    "emoji_usage": 0
  }},
  "suggestions": ["melhoria 1", "melhoria 2"],
  "best_time_to_post": "HH:MM",
  "estimated_reach_boost": "20-40%"
}}

Use hashtags REAIS e RELEVANTES para o nicho turismo/família/Brasil. Nada de genérico."""

        try:
            response = completion(
                model=f"openai/{model}",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Você é especialista em SEO de redes sociais. Responda APENAS JSON válido."},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                max_tokens=1200,
            )
            data = json.loads(response.choices[0].message.content.strip())
            return {
                "success": True,
                "platform": platform,
                "topic": topic,
                "original_text": text,
                **data,
            }
        except Exception as e:
            logger.error(f"SeoOptimizer error: {e}")
            # Fallback: return original with basic hashtags
            basic_hashtags = {
                "instagram": ["#viagem", "#familia", "#turismo", "#brasil", "#ferias"],
                "tiktok": ["#fyp", "#viagem", "#familia"],
                "youtube": ["viagem brasil", "turismo família", "destinos nordeste"],
                "threads": ["#viagem"],
            }.get(platform, ["#viagem"])
            return {
                "success": False,
                "error": str(e)[:200],
                "platform": platform,
                "original_text": text,
                "optimized_text": text,
                "hashtags": basic_hashtags,
                "seo_score": 50,
                "suggestions": ["LLM indisponível — adicione hashtags manualmente"],
            }

    def optimize_batch(self, text: str, topic: str = "") -> Dict[str, Any]:
        """Otimiza para todas as plataformas de uma vez."""
        results = {}
        for platform in ["instagram", "tiktok", "youtube", "threads"]:
            results[platform] = self.optimize(text, platform, topic)
        return {"success": True, "topic": topic, "by_platform": results}
