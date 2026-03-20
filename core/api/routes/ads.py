"""Publisher OS — GET /api/ads/recommendations"""
import logging
from fastapi import APIRouter, Query

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/ads", tags=["ads"])


@router.get("/recommendations")
@router.get("/recommendations/")
async def ad_recommendations(lookback_hours: int = Query(default=24, ge=1, le=168)):
    """Analisa performance orgânica e recomenda posts para impulsionar."""
    from skills.publishing.ad_booster import AdBooster
    ab = AdBooster()
    return ab.recommendations(lookback_hours)
