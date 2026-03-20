import logging
from typing import Dict, Any, List, Optional

from skills.image.thumbnail import ThumbnailCreator # Assumindo que esta skill será criada
from skills.image.carousel import CarouselCreator
from skills.background_remover.remover import BackgroundRemover
from skills.comfyui_generator.generator import ComfyUIGenerator

logger = logging.getLogger(__name__)

class DesignerAgent:
    """Agente especialista em design gráfico para thumbnails, carrosséis e manipulação de imagens."""

    def __init__(self):
        # self.thumbnail_creator = ThumbnailCreator() # Será instanciado quando a skill for criada
        self.carousel_creator = CarouselCreator()
        self.background_remover = BackgroundRemover()
        self.comfyui_generator = ComfyUIGenerator()
        logger.info("🎨 DesignerAgent inicializado.")

    async def create_thumbnail(self, video_title: str, image_path: str, output_path: str, template: str = "default") -> Dict[str, Any]:
        """Cria uma thumbnail otimizada para YouTube ou Reels."""
        logger.info(f"DesignerAgent: Criando thumbnail para \'{video_title}\'...")
        # result = self.thumbnail_creator.create_thumbnail(video_title, image_path, output_path, template)
        # return result
        return {"status": "error", "message": "Skill ThumbnailCreator ainda não implementada."}

    async def create_carousel(self, texts: List[str], output_dir: str, template: str = "default") -> Dict[str, Any]:
        """Cria um carrossel de imagens a partir de textos."""
        logger.info(f"DesignerAgent: Criando carrossel com {len(texts)} slides...")
        result = await self.carousel_creator.create_carousel(texts, output_dir, template)
        if result["status"] == "success":
            logger.info(f"DesignerAgent: Carrossel criado em: {output_dir}")
        else:
            logger.error(f"DesignerAgent: Falha ao criar carrossel: {result['message']}")
        return result

    def remove_background(self, input_image_path: str, output_image_path: str) -> Dict[str, Any]:
        """Remove o fundo de uma imagem."""
        logger.info(f"DesignerAgent: Removendo fundo de {input_image_path}...")
        result = self.background_remover.remove_background(input_image_path, output_image_path)
        if result["status"] == "success":
            logger.info(f"DesignerAgent: Fundo removido para: {output_image_path}")
        else:
            logger.error(f"DesignerAgent: Falha ao remover fundo: {result['message']}")
        return result

    async def generate_image_with_comfyui(self, prompt: str, output_filename: str) -> Dict[str, Any]:
        """Gera uma imagem usando ComfyUI."""
        logger.info(f"DesignerAgent: Gerando imagem com ComfyUI para: {prompt}...")
        result = await self.comfyui_generator.generate_image(prompt, output_filename)
        if result["status"] == "success":
            logger.info(f"DesignerAgent: Imagem gerada para: {output_filename}")
        else:
            logger.error(f"DesignerAgent: Falha ao gerar imagem: {result['message']}")
        return result

# Exemplo de uso (apenas para teste direto do script)
if __name__ == "__main__":
    # Exemplo de uso simulado
    pass
