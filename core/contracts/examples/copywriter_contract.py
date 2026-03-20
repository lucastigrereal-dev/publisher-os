"""
Exemplo de SkillContract concreto: Copywriter para Instagram.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from core.contracts.skill_contract import SkillContract

class CopywriterInput(BaseModel):
    topic: str = Field(..., description="Tema ou contexto do conteúdo")
    page_id: str = Field(..., description="ID da página Instagram (ex: afamiliatigrereal)")
    format_type: str = Field("carrossel", description="Formato: carrossel, reel, story, feed")
    tone: str = Field("inspirador", description="Tom: inspirador, educativo, urgente, emocional")
    cta: Optional[str] = Field(None, description="Call-to-action específico")
    max_chars: int = Field(2200, description="Máximo de caracteres para caption")

class CopywriterOutput(BaseModel):
    hook: str = Field(..., description="Primeira linha de impacto")
    body: str = Field(..., description="Corpo do conteúdo")
    cta: str = Field(..., description="Call-to-action")
    hashtags: List[str] = Field(default_factory=list, description="Hashtags sugeridas")
    full_caption: str = Field(..., description="Caption completo pronto para postagem")
    char_count: int = Field(0, description="Número de caracteres do caption")
    estimated_reach_multiplier: float = Field(1.0, description="Multiplicador de alcance estimado")

class CopywriterContract(SkillContract[CopywriterInput, CopywriterOutput]):
    name = "copywriter"
    description = "Gera copy completo para Instagram (hook + body + CTA + hashtags)"
    input_schema = CopywriterInput
    output_schema = CopywriterOutput
    timeout_seconds = 60
    max_retries = 2

    async def _execute(self, input_data: CopywriterInput) -> CopywriterOutput:
        from intelligence.config import MEDIUM_LLM
        prompt = f"""Crie um copy para Instagram sobre: {input_data.topic}
Página: @{input_data.page_id} | Formato: {input_data.format_type} | Tom: {input_data.tone}
Responda com: hook (1 frase impactante), body (2-3 parágrafos), cta (1 frase), hashtags (10)."""
        response = MEDIUM_LLM.call([{{"role": "user", "content": prompt}}])
        text = str(response) if response else ""
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        hook = lines[0] if lines else f"Descubra sobre {input_data.topic}"
        body = "\n".join(lines[1:-1]) if len(lines) > 2 else text
        cta_text = input_data.cta or (lines[-1] if lines else "Salve esse post!")
        full = f"{hook}\n\n{body}\n\n{cta_text}"
        return CopywriterOutput(
            hook=hook, body=body, cta=cta_text,
            hashtags=[f"#{input_data.topic.replace(' ','')}"],
            full_caption=full, char_count=len(full),
            estimated_reach_multiplier=1.2
        )
