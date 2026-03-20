"""Publisher OS — POST /api/creative/brief"""
import logging
from fastapi import APIRouter
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/creative", tags=["creative"])


class BriefRequest(BaseModel):
    topic: str
    campaign: str = "geral"
    audience: str = "famílias brasileiras viajantes"
    platform: str = "instagram"


@router.post("/brief")
@router.post("/brief/")
async def creative_brief(req: BriefRequest):
    """Gera briefing criativo completo: conceito, estilo visual, variações."""
    from skills.strategy.creative_director import CreativeDirector
    cd = CreativeDirector()
    return cd.brief(req.topic, req.campaign, req.audience, req.platform)


@router.get("/brief")
@router.get("/brief/")
async def creative_brief_get(topic: str = "praias do nordeste", platform: str = "instagram"):
    """GET version for quick testing."""
    from skills.strategy.creative_director import CreativeDirector
    cd = CreativeDirector()
    return cd.brief(topic, platform=platform)
