"""Publisher OS — Skill: calendario_editorial
Monta calendário editorial consolidado."""
import json
from typing import Dict, Any
from litellm import completion
from core.policy_engine import get_engine

class CalendarioEditorial:
    def __init__(self):
        self.engine = get_engine()

    def run(self, periodo: str = "proximos_7_dias", fonte: str = "supabase") -> Dict[str, Any]:
        # TODO: Integrar com Supabase pra ler jobs existentes e slots vazios
        # Por enquanto, gera sugestão baseada em LLM
        model = self.engine.choose_model("caption")
        prompt = f"""Monte um calendário editorial para {periodo}.
Distribua entre: Instagram (reels, carrossel, stories), TikTok, YouTube, Threads.
Formato JSON: {{"calendario": [{{"data": "...", "plataforma": "...", "tipo": "...", "tema": "...", "status": "sugerido"}}]}}"""

        response = completion(model=model, messages=[
            {"role": "system", "content": "Editor-chefe de conteúdo. JSON only."},
            {"role": "user", "content": prompt}
        ], response_format={"type": "json_object"}, max_tokens=2000)
        return {"success": True, "calendario": json.loads(response.choices[0].message.content.strip())}
