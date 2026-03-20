"""Publisher OS — TTS Narrator (edge-tts, grátis, sem GPU)."""
import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Vozes PT-BR disponíveis no edge-tts
VOICES = {
    "masculina": "pt-BR-AntonioNeural",
    "feminina": "pt-BR-FranciscaNeural",
    "default": "pt-BR-AntonioNeural",
}


class Narrator:
    def __init__(self, voice: str = "masculina", output_dir: str = "storage/outputs/audio"):
        self.voice = VOICES.get(voice, VOICES["default"])
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Narrator inicializado com voz: {self.voice}")

    def generate_speech(self, text: str, voice: str = None, output_name: Optional[str] = None) -> Dict[str, Any]:
        """Gera audio MP3 a partir de texto usando edge-tts."""
        voice = voice or self.voice
        if voice in VOICES:
            voice = VOICES[voice]

        if not output_name:
            output_name = f"speech_{abs(hash(text)) % 100000}.mp3"
        if not output_name.endswith(".mp3"):
            output_name += ".mp3"

        output_path = self.output_dir / output_name

        try:
            import edge_tts
            async def _generate():
                comm = edge_tts.Communicate(text, voice)
                await comm.save(str(output_path))

            asyncio.run(_generate())
            logger.info(f"TTS gerado: {output_path}")
            return {"status": "success", "file_path": str(output_path)}
        except Exception as e:
            logger.error(f"Erro TTS: {e}")
            return {"status": "error", "message": str(e)}

    # Alias para compatibilidade
    def narrate(self, text: str, output_name: Optional[str] = None) -> Dict[str, Any]:
        return self.generate_speech(text, output_name=output_name)
