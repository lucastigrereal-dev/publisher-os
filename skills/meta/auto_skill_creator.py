"""Publisher OS — Skill: auto_skill_creator
Detecta padrões de jobs e propõe novas skills automaticamente."""
import json
from typing import Dict, Any
from litellm import completion
from core.policy_engine import get_engine

class AutoSkillCreator:
    def __init__(self):
        self.engine = get_engine()

    def analyze_and_propose(self, janela_dias: int = 30) -> Dict[str, Any]:
        # TODO: Ler jobs reais do Supabase e detectar padrões
        model = self.engine.choose_model("analise_profunda")
        prompt = f"""Analise os últimos {janela_dias} dias de jobs do Publisher OS.
Identifique padrões repetitivos que poderiam virar novas skills.
Responda em JSON: {{"novas_skills": [{{"nome": "...", "descricao": "...", "motivo": "...", "input_sugerido": {{}}, "output_sugerido": {{}}}}]}}"""

        response = completion(model=model, messages=[
            {"role": "system", "content": "Arquiteto de sistemas de IA. JSON only."},
            {"role": "user", "content": prompt}
        ], response_format={"type": "json_object"}, max_tokens=2000)
        return {"success": True, "proposals": json.loads(response.choices[0].message.content.strip())}
