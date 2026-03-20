#!/usr/bin/env python3
"""
Publisher OS — Video Skill (Camada 6: Vídeo / Edição)
Motor de edição programática utilizando MoviePy e FFmpeg para cortes e conversões.
"""

import os
import logging
from pathlib import Path

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-clipper")

class Clipper:
    """Motor de edição de vídeo utilizando MoviePy e FFmpeg."""
    
    def __init__(self, output_dir="storage/outputs/videos"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Verificar se MoviePy está instalado
        try:
            from moviepy import VideoFileClip, CompositeVideoClip, vfx
            self.VideoFileClip = VideoFileClip
            self.CompositeVideoClip = CompositeVideoClip
            self.vfx = vfx
            logger.info("✅ MoviePy encontrado.")
        except ImportError:
            logger.error("❌ MoviePy não instalado. Instale-o com: pip install moviepy")
            raise RuntimeError("MoviePy não instalado.")

    def cut_segment(self, input_path, start_time, end_time, output_name=None):
        """Corta um segmento do vídeo de entrada utilizando MoviePy."""
        input_path = Path(input_path)
        if not output_name:
            output_name = f"{input_path.stem}_clip_{int(start_time)}_{int(end_time)}{input_path.suffix}"
        
        output_path = self.output_dir / output_name
        
        logger.info(f"🚀 Cortando segmento de {start_time}s até {end_time}s de: {input_path}")
        
        try:
            clip = self.VideoFileClip(str(input_path)).subclipped(start_time, end_time)
            clip.write_videofile(str(output_path), codec="libx264", audio_codec="aac", logger=None)
            clip.close()
            logger.info(f"✅ Segmento cortado com sucesso: {output_path}")
            return {"status": "success", "file_path": str(output_path)}
        except Exception as e:
            logger.error(f"❌ Erro ao cortar segmento com MoviePy: {e}")
            return {"status": "error", "message": str(e)}

    def convert_to_vertical(self, input_path, output_name=None):
        """Converte um vídeo horizontal para vertical (9:16) utilizando MoviePy."""
        input_path = Path(input_path)
        if not output_name:
            output_name = f"{input_path.stem}_vertical{input_path.suffix}"
        
        output_path = self.output_dir / output_name
        
        logger.info(f"🚀 Convertendo vídeo para vertical (9:16): {input_path}")
        
        try:
            clip = self.VideoFileClip(str(input_path))
            w, h = clip.size
            
            # Se já for vertical ou quadrado, não precisa converter
            if h > w:
                logger.info("Vídeo já é vertical ou quadrado, não é necessária conversão.")
                return {"status": "success", "file_path": str(input_path)}

            # Calcula as novas dimensões para 9:16
            new_w = h * 9 / 16
            if new_w > w: # Se o vídeo for muito estreito, preenche com barras laterais
                final_w = int(h * 9 / 16)
                final_h = h
                # Cria um fundo preto e centraliza o vídeo original
                bg_clip = self.VideoFileClip(str(input_path)).resize(height=final_h).set_pos(('center', 'center')).set_duration(clip.duration)
                final_clip = self.CompositeVideoClip([bg_clip.set_opacity(0), clip.set_pos(('center', 'center'))], size=(final_w, final_h))
            else: # Se o vídeo for largo, corta as laterais
                final_w = int(w)
                final_h = int(w * 16 / 9)
                final_clip = clip.resize(width=final_w).crop(y_center=clip.h / 2, height=final_h)

            final_clip.write_videofile(str(output_path), codec="libx264", audio_codec="aac")
            clip.close()
            final_clip.close()
            logger.info(f"✅ Conversão vertical concluída: {output_path}")
            return {"status": "success", "file_path": str(output_path)}
        except Exception as e:
            logger.error(f"❌ Erro ao converter para vertical com MoviePy: {e}")
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Exemplo rápido de teste
    import argparse
    parser = argparse.ArgumentParser(description="Teste do Clipper Skill")
    parser.add_argument("video", help="Caminho do arquivo de vídeo")
    parser.add_argument("--start", type=float, default=0, help="Tempo de início")
    parser.add_argument("--end", type=float, default=10, help="Tempo de fim")
    parser.add_argument("--vertical", action="store_true", help="Converter para vertical")
    args = parser.parse_args()
    
    clipper = Clipper()
    if args.vertical:
        clipper.convert_to_vertical(args.video)
    else:
        clipper.cut_segment(args.video, args.start, args.end)
