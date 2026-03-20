"""Publisher OS — POST /api/audio/enhance"""
import logging
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/audio", tags=["audio"])


class AudioRequest(BaseModel):
    file_path: str
    mode: str = "full_enhance"
    output_path: Optional[str] = None


class VideoAudioRequest(BaseModel):
    video_path: str
    mode: str = "full_enhance"


@router.post("/enhance")
@router.post("/enhance/")
async def enhance_audio(req: AudioRequest):
    """Melhora qualidade do áudio: normalize | denoise | eq_voice | full_enhance."""
    from skills.audio.audio_enhancer import AudioEnhancer
    ae = AudioEnhancer()
    return ae.enhance(req.file_path, req.mode, req.output_path)


@router.post("/enhance-video")
@router.post("/enhance-video/")
async def enhance_video_audio(req: VideoAudioRequest):
    """Extrai áudio do vídeo, processa e remonta."""
    from skills.audio.audio_enhancer import AudioEnhancer
    ae = AudioEnhancer()
    return ae.enhance_video_audio(req.video_path, req.mode)


@router.get("/modes")
async def list_modes():
    return {
        "modes": [
            {"name": "normalize", "description": "EBU R128: -16 LUFS, -1.5 dBTP"},
            {"name": "denoise", "description": "FFT noise reduction -25 dB"},
            {"name": "eq_voice", "description": "EQ: corta 200Hz, realça 3kHz"},
            {"name": "full_enhance", "description": "Pipeline completo: denoise + EQ + normalize"},
        ]
    }
