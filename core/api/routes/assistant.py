"""Publisher OS — GET /api/assistant/briefing"""
import logging
from fastapi import APIRouter, Query

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/assistant", tags=["assistant"])


@router.get("/briefing")
@router.get("/briefing/")
async def ceo_briefing(ceo_name: str = Query(default="Tigrão")):
    """Briefing executivo completo: stats + PM + trends + recomendações."""
    from skills.strategy.ceo_assistant import CeoAssistant
    ca = CeoAssistant()
    return ca.briefing(ceo_name)
