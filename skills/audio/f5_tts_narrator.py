"""
F5-TTS Voice Clone — voz consistente por página Instagram.
10-30 segundos de sample de áudio = voz clonada.
R$0 vs ElevenLabs R$0.50/min.
Fallback: edge-tts (já instalado) se F5-TTS não disponível.
"""
import subprocess
import tempfile
import os
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger("f5_tts")

VOICE_DIR = Path("/app/assets/voices")
VOICE_MAP = {
    "afamiliatigrereal": "afamilia_voice.wav",
    "lucastigrereal": "lucastigre_voice.wav",
    "oquecomeremnatal": "oquecomer_voice.wav",
    "ondeirolimpia": "ondeirolim_voice.wav",
    "oinatalrn": "oinatal_voice.wav",
    "agenteviajabrasil": "agenteviaja_voice.wav",
}
DEFAULT_VOICE = "default_narrator.wav"


def _check_f5tts() -> bool:
    """Verifica se F5-TTS está instalado."""
    try:
        result = subprocess.run(["f5-tts_infer-cli", "--help"], capture_output=True, timeout=5)
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def _get_voice_path(page_id: str) -> str:
    """Retorna path do sample de voz pra página."""
    filename = VOICE_MAP.get(page_id, DEFAULT_VOICE)
    path = VOICE_DIR / filename
    if path.exists():
        return str(path)
    # Fallback pra default
    default = VOICE_DIR / DEFAULT_VOICE
    if default.exists():
        return str(default)
    return ""


async def narrate_f5tts(text: str, page_id: str, output_path: str = None, speed: float = 1.0) -> dict:
    """Gera narração com F5-TTS voice clone."""
    if not _check_f5tts():
        return await narrate_edge_tts(text, page_id, output_path)

    voice_sample = _get_voice_path(page_id)
    if not voice_sample:
        return await narrate_edge_tts(text, page_id, output_path)

    if not output_path:
        output_path = tempfile.mktemp(suffix=".wav")

    try:
        cmd = [
            "f5-tts_infer-cli",
            "--model", "F5TTS_v1_Base",
            "--ref_audio", voice_sample,
            "--ref_text", "",
            "--gen_text", text,
            "--output_dir", str(Path(output_path).parent),
            "--output_file", Path(output_path).name,
            "--speed", str(speed),
            "--nfe_step", "16",
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode != 0:
            logger.warning(f"F5-TTS falhou: {result.stderr[:200]}. Usando edge-tts fallback.")
            return await narrate_edge_tts(text, page_id, output_path)

        return {
            "status": "ok",
            "path": output_path,
            "engine": "f5-tts",
            "voice_cloned": True,
            "page_id": page_id,
            "text_length": len(text),
            "cost": 0
        }
    except Exception as e:
        logger.error(f"F5-TTS error: {e}")
        return await narrate_edge_tts(text, page_id, output_path)


async def narrate_edge_tts(text: str, page_id: str, output_path: str = None) -> dict:
    """Fallback: edge-tts (já instalado no container)."""
    if not output_path:
        output_path = tempfile.mktemp(suffix=".mp3")

    # Vozes pt-BR por página
    voice_map = {
        "afamiliatigrereal": "pt-BR-AntonioNeural",
        "lucastigrereal": "pt-BR-AntonioNeural",
        "oquecomeremnatal": "pt-BR-FranciscaNeural",
        "ondeirolimpia": "pt-BR-FranciscaNeural",
        "oinatalrn": "pt-BR-AntonioNeural",
        "agenteviajabrasil": "pt-BR-FranciscaNeural",
    }
    voice = voice_map.get(page_id, "pt-BR-AntonioNeural")

    try:
        cmd = ["edge-tts", "--voice", voice, "--text", text, "--write-media", output_path]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)

        return {
            "status": "ok",
            "path": output_path,
            "engine": "edge-tts",
            "voice_cloned": False,
            "voice": voice,
            "page_id": page_id,
            "text_length": len(text),
            "cost": 0
        }
    except Exception as e:
        return {"status": "error", "error": str(e), "engine": "edge-tts"}


def setup_voice_samples():
    """Cria diretório de samples e placeholder."""
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    readme = VOICE_DIR / "README.md"
    if not readme.exists():
        readme.write_text("""# Voice Samples
Coloque aqui arquivos .wav de 10-30 segundos para cada página.
O F5-TTS clona a voz automaticamente.

Formatos aceitos: WAV, 16kHz+, mono ou stereo.

Exemplo: gravar 15s de narração natural e salvar como afamilia_voice.wav

Mapa de arquivos:
- afamilia_voice.wav     → @afamiliatigrereal
- lucastigre_voice.wav   → @lucastigrereal
- oquecomer_voice.wav    → @oquecomeremnatal
- ondeirolim_voice.wav   → @ondeirolimpia
- oinatal_voice.wav      → @oinatalrn
- agenteviaja_voice.wav  → @agenteviajabrasil
- default_narrator.wav   → fallback para todas
""")
    logger.info(f"Voice samples dir: {VOICE_DIR}")
