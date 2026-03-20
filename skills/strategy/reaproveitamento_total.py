"""Publisher OS — Skill: reaproveitamento_total
Qualquer ativo → múltiplos formatos (reels, carrossel, thread, posts)."""
import json
from typing import Dict, Any
from litellm import completion
from core.policy_engine import get_engine

class ReaproveitamentoTotal:
    def __init__(self):
        self.engine = get_engine()

    def run(self, tipo_ativo: str, fonte: str, client_id: str = "familia_tigre") -> Dict[str, Any]:
        model = self.engine.choose_model("roteiro_completo")
        prompt = f"""Dado este ativo ({tipo_ativo}), gere um plano de reaproveitamento completo em JSON:
Fonte: {fonte}
Gere: resumo, 3 roteiros de reels (30s), 1 carrossel (7 slides), 1 thread (8 posts), 3 posts rápidos.
Responda APENAS JSON."""

        response = completion(model=model, messages=[
            {"role": "system", "content": "Estrategista de conteúdo. Responda só JSON."},
            {"role": "user", "content": prompt}
        ], response_format={"type": "json_object"}, max_tokens=2500)
        return {"success": True, "plan": json.loads(response.choices[0].message.content.strip())}
