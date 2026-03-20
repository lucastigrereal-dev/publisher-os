"""Publisher OS — Skill: creative_director
Define conceito visual e briefing criativo antes de qualquer pipeline.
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


class CreativeDirector:
    def __init__(self):
        self.engine = get_engine()

    def brief(
        self,
        tema: str,
        campanha: str = "geral",
        publico: str = "famílias brasileiras viajantes",
        plataforma: str = "instagram",
    ) -> Dict[str, Any]:
        model = self.engine.choose_model("analise_profunda")

        prompt = f"""Você é o Creative Director de uma agência digital focada em turismo e família brasileira.

BRIEFING DO CLIENTE:
- Tema: {tema}
- Campanha: {campanha}
- Público-alvo: {publico}
- Plataforma principal: {plataforma}

Crie um conceito criativo completo em JSON:
{{
  "concept": "título do conceito criativo (5-8 palavras)",
  "concept_description": "descrição do conceito em 2-3 frases",
  "visual_style": "ex: 'lifestyle autêntico, cores quentes, people-centric'",
  "mood": "ex: 'nostálgico e aventureiro'",
  "colors": ["#hex1", "#hex2", "#hex3"],
  "color_names": ["nome1", "nome2", "nome3"],
  "text_tone": "ex: 'familiar, entusiasmado, confiante'",
  "format_recommendation": "reel | carrossel | static | stories",
  "format_reason": "por que esse formato é ideal",
  "reference_vibes": ["ex: 'Globo Repórter estilo aventura'", "ex: 'família Tigre real, não modelo'"],
  "variations": [
    {{
      "title": "Abordagem 1 — Emocional",
      "approach": "foco em emoção e nostalgia",
      "hook": "hook de abertura pra essa abordagem"
    }},
    {{
      "title": "Abordagem 2 — Educacional",
      "approach": "foco em dicas práticas e informação",
      "hook": "hook de abertura"
    }},
    {{
      "title": "Abordagem 3 — Engajamento",
      "approach": "foco em gerar comentários e compartilhamentos",
      "hook": "hook de abertura"
    }}
  ],
  "dos": ["o que fazer"],
  "donts": ["o que evitar"],
  "benchmark_posts": ["tipo de post que serve de referência"]
}}

Gere um conceito REAL e específico para o tema '{tema}'. Não use placeholders."""

        try:
            response = completion(
                model=f"openai/{model}",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Você é um Creative Director sênior. Responda APENAS em JSON válido."},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                max_tokens=2000,
            )
            data = json.loads(response.choices[0].message.content.strip())
            return {
                "success": True,
                "tema": tema,
                "campanha": campanha,
                "publico": publico,
                "plataforma": plataforma,
                **data,
            }
        except Exception as e:
            logger.error(f"CreativeDirector error: {e}")
            return {
                "success": False,
                "error": str(e),
                "concept": f"Conceito para {tema}",
                "visual_style": "autêntico e humano",
                "mood": "inspirador",
                "colors": ["#F97316", "#3B82F6", "#22C55E"],
                "color_names": ["laranja vibrante", "azul confiança", "verde natureza"],
                "text_tone": "familiar e entusiasmado",
                "format_recommendation": "reel",
                "variations": [],
            }
