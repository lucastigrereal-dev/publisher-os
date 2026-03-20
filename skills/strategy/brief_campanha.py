"""Publisher OS — Skill: brief_campanha_30dias
Plano de conteúdo de 30 dias."""
import json
from typing import Dict, Any, List
from litellm import completion
from core.policy_engine import get_engine

class BriefCampanha:
    def __init__(self):
        self.engine = get_engine()

    def run(self, nicho: str, objetivo: str, plataformas: List[str] = None) -> Dict[str, Any]:
        if plataformas is None:
            plataformas = ["instagram", "tiktok", "youtube"]
        model = self.engine.choose_model("roteiro_completo")
        prompt = f"""Crie um plano de conteúdo de 30 dias em JSON:
Nicho: {nicho} | Objetivo: {objetivo} | Plataformas: {', '.join(plataformas)}
Formato: {{"cronograma": [{{"dia": 1, "tema": "...", "formato": "reel/carrossel/post/shorts", "plataforma": "...", "cta": "..."}}]}}
Gere todos os 30 dias com temas reais e variados."""

        response = completion(model=model, messages=[
            {"role": "system", "content": "Planejador de conteúdo profissional. Responda só JSON."},
            {"role": "user", "content": prompt}
        ], response_format={"type": "json_object"}, max_tokens=3000)
        return {"success": True, "brief": json.loads(response.choices[0].message.content.strip())}
