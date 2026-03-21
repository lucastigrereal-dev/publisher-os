"""Publisher OS — Skill: humanizer
Remove padrões de IA do texto, tornando-o mais natural e humano."""
import os
from litellm import completion
from core.policy_engine import get_engine

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

class Humanizer:
    def __init__(self):
        self.engine = get_engine()

    def humanize(self, text: str) -> str:
        model = self.engine.choose_model("caption")
        response = completion(
            model=f"openai/{model}",
            api_base=PROXY_BASE,
            api_key=PROXY_KEY,
            messages=[
                {"role": "system", "content": """Reescreva o texto abaixo mantendo o significado mas removendo TODOS os padrões típicos de IA:
- Remova "Descubra como", "Neste post", "Vamos explorar"
- Remova listas com emojis no início
- Remova frases genéricas de encerramento
- Use linguagem natural, como se uma pessoa real escrevesse
- Mantenha o tom original (se é divertido, mantenha divertido)
- NÃO adicione nada novo, apenas reescreva de forma mais humana
Retorne APENAS o texto reescrito, sem explicações."""},
                {"role": "user", "content": text}
            ],
            max_tokens=len(text) * 2
        )
        return response.choices[0].message.content.strip()
