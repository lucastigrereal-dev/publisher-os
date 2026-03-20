import logging
from typing import Dict, Any, List, Optional

from skills.video.clipper import Clipper
from skills.video.subtitler import Subtitler
from skills.video.composer import VideoComposer
from skills.background_remover.remover import BackgroundRemover
from skills.comfyui_generator.generator import ComfyUIGenerator

logger = logging.getLogger(__name__)

class EditorAgent:
    """Agente especialista em edição de vídeo, legendagem, composição e manipulação de imagens."""

    def __init__(self):
        self.clipper = Clipper()
        self.subtitler = Subtitler()
        self.composer = VideoComposer()
        self.background_remover = BackgroundRemover()
        self.comfyui_generator = ComfyUIGenerator()
        logger.info("✂️ EditorAgent inicializado.")

    def clip_video(self, input_path: str, output_path: str, start_time: float, end_time: float) -> Dict[str, Any]:
        """Corta um segmento de vídeo."""
        logger.info(f"EditorAgent: Cortando vídeo de {start_time}s a {end_time}s em {input_path}...")
        result = self.clipper.clip_video(input_path, output_path, start_time, end_time)
        if result["status"] == "success":
            logger.info(f"EditorAgent: Vídeo cortado para: {output_path}")
        else:
            logger.error(f"EditorAgent: Falha ao cortar vídeo: {result['message']}")
        return result

    def add_subtitles(self, video_path: str, srt_path: str, output_path: str, font_size: int = 24, font_color: str = "white") -> Dict[str, Any]:
        """Adiciona legendas a um vídeo."""
        logger.info(f"EditorAgent: Adicionando legendas de {srt_path} a {video_path}...")
        result = self.subtitler.add_subtitles_to_video(video_path, srt_path, output_path, font_size, font_color)
        if result["status"] == "success":
            logger.info(f"EditorAgent: Legendas adicionadas para: {output_path}")
        else:
            logger.error(f"EditorAgent: Falha ao adicionar legendas: {result['message']}")
        return result

    async def compose_video(self, elements: List[Dict[str, Any]], output_path: str) -> Dict[str, Any]:
        """Compõe um vídeo a partir de múltiplos elementos (vídeos, áudios, imagens, textos)."""
        logger.info(f"EditorAgent: Compondo vídeo para: {output_path}...")
        result = await self.composer.compose_video(elements, output_path)
        if result["status"] == "success":
            logger.info(f"EditorAgent: Vídeo composto para: {output_path}")
        else:
            logger.error(f"EditorAgent: Falha ao compor vídeo: {result['message']}")
        return result

    def remove_background(self, input_image_path: str, output_image_path: str) -> Dict[str, Any]:
        """Remove o fundo de uma imagem."""
        logger.info(f"EditorAgent: Removendo fundo de {input_image_path}...")
        result = self.background_remover.remove_background(input_image_path, output_image_path)
        if result["status"] == "success":
            logger.info(f"EditorAgent: Fundo removido para: {output_image_path}")
        else:
            logger.error(f"EditorAgent: Falha ao remover fundo: {result['message']}")
        return result

    async def generate_image(self, prompt: str, output_filename: str) -> Dict[str, Any]:
        """Gera uma imagem usando ComfyUI."""
        logger.info(f"EditorAgent: Gerando imagem com ComfyUI para: {prompt}...")
        result = await self.comfyui_generator.generate_image(prompt, output_filename)
        if result["status"] == "success":
            logger.info(f"EditorAgent: Imagem gerada para: {output_filename}")
        else:
            logger.error(f"EditorAgent: Falha ao gerar imagem: {result['message']}")
        return result

# Exemplo de uso (apenas para teste direto do script)
if __name__ == "__main__":
    # Exemplo de uso simulado
    pass
