"""Publisher OS — POST /api/effects/apply"""
import logging
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/effects", tags=["effects"])


class EffectRequest(BaseModel):
    file_path: str
    effect: str = "fade"
    params: Optional[Dict[str, Any]] = None


@router.post("/apply")
@router.post("/apply/")
async def apply_effect(req: EffectRequest):
    """Aplica efeito de motion via FFmpeg: zoom_in, ken_burns, fade, speed_ramp, transition_slide."""
    from skills.video.motion_effects import MotionEffects
    me = MotionEffects()
    return me.apply(req.file_path, req.effect, req.params or {})


@router.get("/list")
async def list_effects():
    return {
        "effects": [
            {"name": "zoom_in", "description": "Zoom progressivo de 1x a 1.5x"},
            {"name": "ken_burns", "description": "Pan + zoom suave estilo documentário"},
            {"name": "fade", "description": "Fade in + fade out nos extremos"},
            {"name": "fade_in", "description": "Fade in apenas"},
            {"name": "fade_out", "description": "Fade out apenas"},
            {"name": "speed_ramp", "description": "Velocidade variável: rápido→normal→lento"},
            {"name": "transition_slide", "description": "Transição slide entre 2 clips (requer second_path)"},
        ]
    }
