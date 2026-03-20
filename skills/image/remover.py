#!/usr/bin/env python3
"""
Publisher OS — Background Remover Skill (Camada 7: Geração de Conteúdo / Design)
Motor de remoção de fundo de imagens utilizando a biblioteca Rembg.
"""

import os
import logging
from pathlib import Path
from PIL import Image

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-background-remover")

class BackgroundRemover:
    """Motor de remoção de fundo de imagens utilizando Rembg."""
    
    def __init__(self, output_dir="storage/outputs/images"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            from rembg import remove, new_session
            self.remove = remove
            self.new_session = new_session
            self.session = self.new_session()
            logger.info("✅ Rembg encontrado e sessão inicializada.")
        except ImportError:
            logger.error("❌ Rembg não instalado. Instale-o com: pip install rembg[cpu]")
            raise RuntimeError("Rembg não instalado.")

    def remove_background(self, input_image_path, output_image_path=None, model="u2net"):
        """Remove o fundo de uma imagem e salva o resultado como PNG transparente."""
        input_path = Path(input_image_path)
        if not input_path.exists():
            logger.error(f"❌ Imagem de entrada não encontrada: {input_image_path}")
            return {"status": "error", "message": "Imagem de entrada não encontrada."}

        if not output_image_path:
            output_image_path = self.output_dir / f"{input_path.stem}_no_bg.png"
        else:
            output_image_path = Path(output_image_path)
            output_image_path.parent.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"🚀 Removendo fundo da imagem: {input_image_path} com modelo {model}")
        
        try:
            with open(input_path, 'rb') as i:
                input_bytes = i.read()
                output_bytes = self.remove(input_bytes, session=self.session, model=model)
            
            with open(output_image_path, 'wb') as o:
                o.write(output_bytes)

            logger.info(f"✅ Fundo removido com sucesso. Imagem salva em: {output_image_path}")
            return {"status": "success", "file_path": str(output_image_path)}
        except Exception as e:
            logger.error(f"❌ Erro ao remover fundo da imagem: {e}")
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Exemplo rápido de teste
    import argparse
    parser = argparse.ArgumentParser(description="Teste do BackgroundRemover Skill")
    parser.add_argument("input", help="Caminho da imagem de entrada")
    parser.add_argument("--output", help="Caminho da imagem de saída (opcional)")
    parser.add_argument("--model", default="u2net", help="Modelo Rembg a ser usado (ex: u2net, u2netp, u2net_human_seg)")
    args = parser.parse_args()
    
    remover = BackgroundRemover()
    result = remover.remove_background(args.input, args.output, args.model)
    if result["status"] == "success":
        print(f"Fundo removido com sucesso: {result['file_path']}")
    else:
        print(f"Erro: {result['message']}")
