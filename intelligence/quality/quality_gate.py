from pydantic import BaseModel, Field
from typing import Optional
from dataclasses import dataclass
import json
import logging

logger = logging.getLogger(__name__)

@dataclass
class QualityDimension:
    name: str
    score: float
    gate_threshold: float
    action: str  # "block", "refine", "warn"
    reason: str = ""

class QualityReport(BaseModel):
    brand_fit: float = Field(..., ge=0, le=100)
    clarity: float = Field(..., ge=0, le=100)
    hook_strength: float = Field(..., ge=0, le=100)
    humanness: float = Field(..., ge=0, le=100)
    platform_fit: float = Field(..., ge=0, le=100)
    novelty: float = Field(..., ge=0, le=100)
    conversion_intent: float = Field(..., ge=0, le=100)
    content_type: str = ""
    page_id: str = ""
    evaluator_model: str = ""
    reasoning: dict = Field(default_factory=dict)
    
    @property
    def composite_score(self) -> float:
        weights = {
            "brand_fit": 0.25, "hook_strength": 0.20, "humanness": 0.18,
            "clarity": 0.15, "platform_fit": 0.12, "conversion_intent": 0.07, "novelty": 0.03,
        }
        return sum(getattr(self, k) * v for k, v in weights.items())
    
    @property
    def dimensions(self) -> list:
        hook_gate = 80 if self.content_type in ("reel_caption", "reel") else 70
        return [
            QualityDimension("brand_fit", self.brand_fit, 85, "block"),
            QualityDimension("clarity", self.clarity, 70, "refine"),
            QualityDimension("hook_strength", self.hook_strength, hook_gate, "refine"),
            QualityDimension("humanness", self.humanness, 75, "refine"),
            QualityDimension("platform_fit", self.platform_fit, 80, "refine"),
            QualityDimension("novelty", self.novelty, 60, "warn"),
            QualityDimension("conversion_intent", self.conversion_intent, 65, "warn"),
        ]
    
    @property
    def gates_failed(self) -> list:
        return [d for d in self.dimensions if d.score < d.gate_threshold]
    
    @property
    def decision(self) -> str:
        blockers = [d for d in self.gates_failed if d.action == "block"]
        if blockers:
            return "BLOCKED"
        refinements = [d for d in self.gates_failed if d.action == "refine"]
        if refinements:
            return "REFINE"
        if self.composite_score >= 80:
            return "APPROVED_HIGHLIGHT"
        elif self.composite_score >= 70:
            return "APPROVED"
        return "REFINE"


class QualityGate:
    PROMPT = """Avalie este conteúdo para Instagram em 7 dimensões. Responda APENAS com JSON válido.

PÁGINA: @{page_id}
TIPO: {content_type}
CONTEÚDO:
---
{content}
---

Avalie de 0 a 100:
- brand_fit: Representa a identidade da página?
- clarity: Mensagem clara nos primeiros 3 segundos?
- hook_strength: Gera curiosidade/urgência?
- humanness: Parece humano ou robótico? (100=muito humano)
- platform_fit: Otimizado para {content_type} no Instagram?
- novelty: Ângulo não saturado?
- conversion_intent: CTA claro e coerente?

JSON obrigatório:
{{"brand_fit":<0-100>,"clarity":<0-100>,"hook_strength":<0-100>,"humanness":<0-100>,"platform_fit":<0-100>,"novelty":<0-100>,"conversion_intent":<0-100>,"reasoning":{{"brand_fit":"1 frase","hook_strength":"1 frase","humanness":"1 frase"}}}}"""

    async def evaluate(self, content: str, content_type: str, page_id: str) -> QualityReport:
        from intelligence.config import STRATEGY_LLM
        try:
            prompt = self.PROMPT.format(page_id=page_id, content_type=content_type, content=content)
            response = STRATEGY_LLM.call([{"role": "user", "content": prompt}])
            text = response if isinstance(response, str) else str(response)
            start = text.find("{"  )
            end = text.rfind("}") + 1
            if start >= 0 and end > start:
                data = json.loads(text[start:end])
            else:
                data = {"brand_fit": 50, "clarity": 50, "hook_strength": 50, "humanness": 50, "platform_fit": 50, "novelty": 50, "conversion_intent": 50}
            
            return QualityReport(
                **{k: data.get(k, 50) for k in ["brand_fit", "clarity", "hook_strength", "humanness", "platform_fit", "novelty", "conversion_intent"]},
                content_type=content_type, page_id=page_id, evaluator_model="cloud-strong",
                reasoning=data.get("reasoning", {})
            )
        except Exception as e:
            logger.error(f"QualityGate failed: {e}")
            return QualityReport(brand_fit=50, clarity=50, hook_strength=50, humanness=50, platform_fit=50, novelty=50, conversion_intent=50,
                content_type=content_type, page_id=page_id, evaluator_model="fallback")
