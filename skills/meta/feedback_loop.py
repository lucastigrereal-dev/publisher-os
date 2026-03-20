"""
Feedback Loop — ajusta prompts automaticamente baseado em performance real
"""
import json
from litellm import completion
from loguru import logger

OPTIMIZER_PROMPT = """
Você é um otimizador de prompts de IA.
Analise estes resultados de performance e melhore o prompt.

Prompt atual:
{current_prompt}

Resultados dos últimos 20 usos (engajamento médio: {avg_engagement}):
Melhores outputs (alto engajamento):
{best_samples}

Piores outputs (baixo engajamento):
{worst_samples}

Padrões identificados nos melhores:
{patterns}

Retorne JSON:
{{
  "improved_prompt": "novo prompt melhorado",
  "mudancas": ["mudança 1", "mudança 2"],
  "esperado_melhora_percent": 0
}}
"""

class FeedbackLoop:
    def __init__(self, model: str = "cloud-strong"):
        self.model = model

    def optimize_prompt(self, current_prompt: str, performance_data: list[dict]) -> dict:
        sorted_data = sorted(performance_data, key=lambda x: x.get("engagement", 0), reverse=True)
        best  = sorted_data[:5]
        worst = sorted_data[-5:]
        avg_engagement = sum(d.get("engagement", 0) for d in performance_data) / max(len(performance_data), 1)

        prompt = OPTIMIZER_PROMPT.format(
            current_prompt=current_prompt[:1000],
            avg_engagement=round(avg_engagement, 2),
            best_samples=json.dumps(best, ensure_ascii=False)[:500],
            worst_samples=json.dumps(worst, ensure_ascii=False)[:500],
            patterns="detectar automaticamente via LLM",
        )
        logger.info(f"FeedbackLoop: otimizando prompt com {len(performance_data)} amostras")
        resp = completion(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
        )
        result = json.loads(resp.choices[0].message.content)
        logger.success(f"FeedbackLoop: melhora esperada={result.get('esperado_melhora_percent')}%")
        return result
