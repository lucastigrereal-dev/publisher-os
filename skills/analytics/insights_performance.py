"""Publisher OS — Skill: insights_performance
Analisa por que conteúdos funcionaram ou floparam."""
import json
from typing import Dict, Any
from litellm import completion
from core.policy_engine import get_engine

class InsightsPerformance:
    def __init__(self):
        self.engine = get_engine()

    def analyze(self, periodo: str, plataforma: str, metricas: Dict = None) -> Dict[str, Any]:
        model = self.engine.choose_model("analise_profunda")
        prompt = f"""Analise os dados de performance abaixo e gere insights acionáveis:
Período: {periodo} | Plataforma: {plataforma}
Métricas: {json.dumps(metricas or {}, ensure_ascii=False)}

Responda em JSON: {{"insights": [{{"tipo": "sucesso/flop/oportunidade", "descricao": "...", "acao_sugerida": "..."}}]}}"""

        response = completion(model=model, messages=[
            {"role": "system", "content": "Analista de performance de conteúdo. JSON only."},
            {"role": "user", "content": prompt}
        ], response_format={"type": "json_object"}, max_tokens=1500)
        return {"success": True, "analysis": json.loads(response.choices[0].message.content.strip())}
