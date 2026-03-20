#!/usr/bin/env python3
"""
Publisher OS — Image Skill (Camada 7: Geração de Conteúdo / Design)
Motor de geração de carrosséis a partir de templates HTML/CSS utilizando html2image.
"""

import os
import logging
from pathlib import Path

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("publisher-os-carousel")

class CarouselCreator:
    """Motor de geração de carrosséis a partir de templates HTML/CSS."""
    
    def __init__(self, template_name="clean", output_dir="storage/outputs/images"):
        self.template_name = template_name
        self.output_dir = Path(output_dir)
        self.template_path = Path(__file__).parent.parent.parent / "templates" / "carousel"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Verificar se html2image está instalado
        try:
            from html2image import Html2Image
            self.hti = Html2Image(
                output_path=str(self.output_dir),
                custom_flags=['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage']
            )
            logger.info(f"✅ CarouselCreator inicializado com template {template_name}.")
        except ImportError:
            logger.error("❌ html2image não instalado. Instale-o com: pip install html2image")
            raise RuntimeError("html2image não instalado.")

    def generate_slide(self, title, content, slide_num, total_slides):
        """Gera um único slide de carrossel a partir de um template HTML."""
        logger.info(f"🎨 Gerando slide {slide_num}/{total_slides}: {title}")
        
        # Simulação de template HTML (em uma versão real, leria o arquivo template_clean.html)
        html_content = f"""
        <html>
        <head>
            <style>
                body {{
                    width: 1080px; height: 1350px;
                    background: #121212; color: white;
                    font-family: 'Arial', sans-serif;
                    display: flex; flex-direction: column;
                    justify-content: center; align-items: center;
                    text-align: center; padding: 100px;
                }}
                h1 {{ font-size: 80px; margin-bottom: 50px; color: #FFD700; }}
                p {{ font-size: 40px; line-height: 1.5; }}
                .footer {{ position: absolute; bottom: 50px; font-size: 30px; opacity: 0.5; }}
            </style>
        </head>
        <body>
            <h1>{title}</h1>
            <p>{content}</p>
            <div class="footer">Slide {slide_num} de {total_slides}</div>
        </body>
        </html>
        """
        
        output_name = f"carousel_slide_{slide_num}.png"
        self.hti.screenshot(html_str=html_content, save_as=output_name, size=(1080, 1350))
        
        return str(self.output_dir / output_name)

    def generate_carousel(self, mission_name, topics):
        """Gera um carrossel completo de N slides."""
        logger.info(f"🚀 Iniciando geração de carrossel: {mission_name}")
        
        slides = []
        total = len(topics)
        for i, topic in enumerate(topics):
            slide_path = self.generate_slide(topic.get("title", ""), topic.get("content", ""), i+1, total)
            slides.append(slide_path)
            
        logger.info(f"✅ Carrossel de {total} slides gerado com sucesso!")
        return {"status": "success", "slides": slides, "output_dir": str(self.output_dir)}

if __name__ == "__main__":
    # Exemplo rápido de teste
    import argparse
    parser = argparse.ArgumentParser(description="Teste do CarouselCreator Skill")
    parser.add_argument("title", help="Título do carrossel")
    args = parser.parse_args()
    
    creator = CarouselCreator()
    topics = [
        {"title": args.title, "content": "Introdução ao tema..."},
        {"title": "Dica 1", "content": "Conteúdo da dica 1..."},
        {"title": "Dica 2", "content": "Conteúdo da dica 2..."},
        {"title": "Conclusão", "content": "CTA Final: Siga para mais!"}
    ]
    creator.generate_carousel("teste_carrossel", topics)
