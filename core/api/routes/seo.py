"""Publisher OS — POST /api/seo/optimize"""
import logging
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/seo", tags=["seo"])


class SeoRequest(BaseModel):
    text: str
    platform: str = "instagram"
    topic: str = ""
    brand_name: str = "Família Tigre"


class SeoBatchRequest(BaseModel):
    text: str
    topic: str = ""


@router.post("/optimize")
@router.post("/optimize/")
async def seo_optimize(req: SeoRequest):
    """Otimiza texto, hashtags e SEO para a plataforma indicada."""
    from skills.content.seo_optimizer import SeoOptimizer
    so = SeoOptimizer()
    return so.optimize(req.text, req.platform, req.topic, req.brand_name)


@router.post("/optimize-all")
@router.post("/optimize-all/")
async def seo_optimize_all(req: SeoBatchRequest):
    """Otimiza para todas as plataformas de uma vez."""
    from skills.content.seo_optimizer import SeoOptimizer
    so = SeoOptimizer()
    return so.optimize_batch(req.text, req.topic)
