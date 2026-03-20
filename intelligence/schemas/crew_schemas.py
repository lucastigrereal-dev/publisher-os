"""
Schemas tipados para handoffs entre agentes.
Cada task do CrewAI usa output_pydantic pra garantir estrutura.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date

class StrategyOutput(BaseModel):
    """Output do Diretor Criativo → input do Copywriter"""
    tema_refinado: str = Field(..., description="Tema validado contra trends")
    conceito: str = Field(..., description="Conceito criativo em 1-2 frases")
    tom: str = Field(default="inspiracional", description="Tom de voz")
    formato: str = Field(default="carrossel", description="carrossel|reel|multi_copy")
    pagina: str = Field(default="afamiliatigrereal")
    variacoes: list[str] = Field(default_factory=list, description="3 abordagens diferentes")
    trend_score: float = Field(default=0.0, ge=0, le=100)

class CopyOutput(BaseModel):
    """Output do Copywriter → input do Brand Guard"""
    hook: str = Field(..., min_length=5, max_length=200)
    body: str = Field(..., min_length=20)
    cta: str = Field(..., min_length=5, max_length=150)
    hashtags: list[str] = Field(default_factory=list)
    slides: list[str] = Field(default_factory=list, description="Texto de cada slide se carrossel")
    word_count: int = Field(default=0)

class QualityOutput(BaseModel):
    """Output do Brand Guard → decisão de aprovar/refazer"""
    approved: bool = Field(default=False)
    brand_fit: float = Field(default=0, ge=0, le=100)
    clarity: float = Field(default=0, ge=0, le=100)
    hook_strength: float = Field(default=0, ge=0, le=100)
    humanness: float = Field(default=0, ge=0, le=100)
    platform_fit: float = Field(default=0, ge=0, le=100)
    novelty: float = Field(default=0, ge=0, le=100)
    conversion_intent: float = Field(default=0, ge=0, le=100)
    composite_score: float = Field(default=0, ge=0, le=100)
    feedback: str = Field(default="")
    issues: list[str] = Field(default_factory=list)

class SEOOutput(BaseModel):
    """Output do SEO Specialist"""
    legenda_otimizada: str = Field(default="")
    hashtags: list[str] = Field(default_factory=list)
    keyword_primaria: str = Field(default="")
    alt_text: str = Field(default="")
    seo_score: float = Field(default=0, ge=0, le=100)

class ScheduleOutput(BaseModel):
    """Output do Scheduler"""
    scheduled_date: str = Field(default="")
    scheduled_time: str = Field(default="")
    page: str = Field(default="")
    slot_confirmed: bool = Field(default=False)
    golden_hour: str = Field(default="")

class ContentPackage(BaseModel):
    """Pacote completo de conteúdo produzido pela crew"""
    job_id: str = Field(default="")
    strategy: Optional[StrategyOutput] = None
    copy: Optional[CopyOutput] = None
    quality: Optional[QualityOutput] = None
    seo: Optional[SEOOutput] = None
    schedule: Optional[ScheduleOutput] = None
    status: str = Field(default="draft")
    created_at: str = Field(default="")
