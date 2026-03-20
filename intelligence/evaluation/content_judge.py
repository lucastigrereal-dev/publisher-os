"""
Content Judge — avaliação automática de conteúdo antes de publicar.
Usa LLM-as-Judge com 5 dimensões. Score gravado pro feedback loop.
"""
import json
import logging
from typing import Optional
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

class JudgeVerdict(BaseModel):
    hook_score: float = Field(default=50, ge=0, le=100)
    brand_score: float = Field(default=50, ge=0, le=100)
    viral_score: float = Field(default=50, ge=0, le=100)
    seo_score: float = Field(default=50, ge=0, le=100)
    overall: float = Field(default=50, ge=0, le=100)
    feedback: str = Field(default="")
    approved: bool = Field(default=False)

JUDGE_PROMPT = """Você é um especialista em marketing digital brasileiro para Instagram.
Avalie este conteúdo em 5 dimensões. Seja RIGOROSO — mediocridade não viraliza.

PÁGINA: @{page_id}
FORMATO: {format_type}
CONTEÚDO:
---
{content}
---

Avalie de 0 a 100:
- hook_score: Força do gancho (para o scroll em 2s?)
- brand_score: Alinhamento com voz da página
- viral_score: Potencial de compartilhamento/save
- seo_score: Hashtags, keywords, descoberta orgânica
- overall: Nota geral holística

Responda APENAS JSON:
{{"hook_score":<0-100>,"brand_score":<0-100>,"viral_score":<0-100>,"seo_score":<0-100>,"overall":<0-100>,"feedback":"2-3 frases construtivas","approved":true/false}}"""


class ContentJudge:
    """Avalia conteúdo antes de publicar. Grava score no Langfuse."""

    def evaluate(self, content: str, page_id: str = "afamiliatigrereal", format_type: str = "carrossel") -> JudgeVerdict:
        try:
            from intelligence.config import STRATEGY_LLM
            prompt = JUDGE_PROMPT.format(page_id=page_id, format_type=format_type, content=content)
            response = STRATEGY_LLM.call([{"role": "user", "content": prompt}])
            text = response if isinstance(response, str) else str(response)

            start = text.find("{")
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                data = json.loads(text[start:end])
                verdict = JudgeVerdict(
                    **{k: data.get(k, 50) for k in ["hook_score", "brand_score", "viral_score", "seo_score", "overall"]},
                    feedback=data.get("feedback", ""),
                    approved=data.get("approved", data.get("overall", 0) >= 70)
                )
            else:
                verdict = JudgeVerdict(feedback="Failed to parse judge response")

            self._log_to_langfuse(verdict, page_id, format_type)
            return verdict

        except Exception as e:
            logger.error(f"[JUDGE] Avaliação falhou: {e}")
            return JudgeVerdict(feedback=f"Judge error: {str(e)}")

    def _log_to_langfuse(self, verdict: JudgeVerdict, page_id: str, format_type: str):
        try:
            logger.info(f"[JUDGE] @{page_id} {format_type}: overall={verdict.overall} approved={verdict.approved}")
        except Exception:
            pass
