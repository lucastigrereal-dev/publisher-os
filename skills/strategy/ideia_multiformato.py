"""
Publisher OS — Skill: ideia_multiformato
1 tema → pacote completo: roteiro YT, shorts, carrossel, threads, legendas, CTAs.
"""
import os
import json
from typing import Dict, Any, List
from litellm import completion
from core.policy_engine import get_engine

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")


class IdeiaMultiformato:
    def __init__(self):
        self.engine = get_engine()

    def run(self, tema: str, plataformas: List[str] = None,
            nivel: str = "intermediario", client_id: str = "familia_tigre") -> Dict[str, Any]:

        if plataformas is None:
            plataformas = ["instagram", "youtube", "tiktok", "threads"]

        model = self.engine.choose_model("roteiro_completo")
        client = self.engine.get_client_config(client_id)
        tom = client.get("tom", "divertido, informativo, familiar")

        prompt = f"""Você é um estrategista de conteúdo para redes sociais.
Dado o tema abaixo, gere um pacote COMPLETO de conteúdo para as plataformas: {', '.join(plataformas)}.

TEMA: {tema}
TOM: {tom}
NÍVEL: {nivel}

Responda em JSON com esta estrutura:
{{
  "roteiro_youtube": "Roteiro de 10-15 min com blocos (abertura, desenvolvimento, CTA)",
  "shorts": [
    {{"titulo": "...", "roteiro": "roteiro de 30-60s", "plataforma": "..."}}
  ],
  "carrossel": {{
    "num_slides": 7,
    "slides": [{{"titulo": "...", "texto": "..."}}]
  }},
  "threads": ["post 1/8", "post 2/8", ...],
  "legendas": [
    {{"plataforma": "instagram", "texto": "legenda completa com hashtags"}},
    {{"plataforma": "tiktok", "texto": "legenda curta com hashtags"}}
  ],
  "ctas": ["CTA para seguidores", "CTA para DM", "CTA para link"]
}}

Gere conteúdo REAL, não placeholders. Use ganchos fortes, storytelling e linguagem natural PT-BR."""

        response = completion(
            model=f"openai/{model}",
            api_base=PROXY_BASE,
            api_key=PROXY_KEY,
            messages=[
                {"role": "system", "content": "Gere conteúdo real em português brasileiro. Responda APENAS JSON."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            max_tokens=3000
        )
        result = json.loads(response.choices[0].message.content.strip())
        return {"success": True, "tema": tema, "pacote": result}
