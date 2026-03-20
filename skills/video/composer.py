#!/usr/bin/env python3
"""
Publisher OS — Video Skill (Camada 6: Vídeo / Edição)
Motor de composição de vídeo utilizando MoviePy para combinar elementos de vídeo, áudio e texto.
"""

import os
import logging
from pathlib import Path

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-composer")

class Composer:
    """Motor de composição de vídeo utilizando MoviePy."""
    
    def __init__(self, output_dir="storage/outputs/videos"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            from moviepy.editor import VideoFileClip, AudioFileClip, TextClip, CompositeVideoClip, ColorClip
            self.VideoFileClip = VideoFileClip
            self.AudioFileClip = AudioFileClip
            self.TextClip = TextClip
            self.CompositeVideoClip = CompositeVideoClip
            self.ColorClip = ColorClip
            logger.info("✅ MoviePy encontrado para composição.")
        except ImportError:
            logger.error("❌ MoviePy não instalado. Instale-o com: pip install moviepy")
            raise RuntimeError("MoviePy não instalado.")

    def compose_video_with_audio_and_text(self, video_path, audio_path, text_segments, output_name=None, background_music_path=None):
        """Compõe um vídeo com narração, texto na tela e música de fundo opcional."""
        video_path = Path(video_path)
        audio_path = Path(audio_path)
        
        if not output_name:
            output_name = f"{video_path.stem}_composed{video_path.suffix}"
        
        output_path = self.output_dir / output_name
        
        logger.info(f"🚀 Iniciando composição de vídeo: {video_path} com áudio {audio_path}")
        
        try:
            video_clip = self.VideoFileClip(str(video_path))
            audio_clip = self.AudioFileClip(str(audio_path))
            
            # Ajustar duração do vídeo para a duração do áudio, se necessário
            if audio_clip.duration < video_clip.duration:
                video_clip = video_clip.subclip(0, audio_clip.duration)
            elif audio_clip.duration > video_clip.duration:
                # Se o áudio for mais longo, podemos loopar o vídeo ou adicionar um fundo estático
                # Por simplicidade, vamos cortar o áudio para a duração do vídeo por enquanto
                audio_clip = audio_clip.subclip(0, video_clip.duration)

            final_audio = audio_clip
            if background_music_path:
                bg_music = self.AudioFileClip(str(background_music_path)).set_duration(video_clip.duration).volumex(0.1) # Volume baixo
                final_audio = self.CompositeAudioClip([audio_clip, bg_music])
            
            video_clip = video_clip.set_audio(final_audio)
            
            # Adicionar segmentos de texto
            text_clips = []
            for segment in text_segments:
                text = segment["text"]
                start = segment["start"]
                end = segment["end"]
                
                txt_clip = self.TextClip(text, fontsize=50, color=\'white\', font=\'Arial-Bold\')
                txt_clip = txt_clip.set_pos((\'center\', 0.8), relative=True).set_duration(end - start).set_start(start)
                text_clips.append(txt_clip)
            
            final_clip = self.CompositeVideoClip([video_clip] + text_clips)
            
            final_clip.write_videofile(str(output_path), codec="libx264", audio_codec="aac")
            video_clip.close()
            audio_clip.close()
            final_clip.close()
            logger.info(f"✅ Composição de vídeo concluída: {output_path}")
            return {"status": "success", "file_path": str(output_path)}
        except Exception as e:
            logger.error(f"❌ Erro ao compor vídeo com MoviePy: {e}")
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Exemplo de uso (requer arquivos de vídeo e áudio de teste)
    # from moviepy.editor import ColorClip
    # # Criar um vídeo de cor sólida para teste
    # color_clip = ColorClip(size=(1920, 1080), color=(0, 0, 0), duration=10)
    # color_clip.write_videofile("test_video.mp4", fps=24)
    # # Criar um áudio de teste
    # # from moviepy.editor import AudioFileClip
    # # audio_clip = AudioFileClip("test_audio.mp3")
    # # audio_clip.write_audiofile("test_audio.mp3")

    # composer = Composer()
    # text_segments = [
    #     {"text": "Olá, mundo!", "start": 0, "end": 2},
    #     {"text": "Este é um teste de composição.", "start": 3, "end": 6}
    # ]
    # result = composer.compose_video_with_audio_and_text(
    #     video_path="test_video.mp4",
    #     audio_path="test_audio.mp3", # Substitua por um arquivo de áudio real
    #     text_segments=text_segments,
    #     output_name="composed_output.mp4"
    # )
    # print(result)
    print("Execute este script com arquivos de vídeo e áudio reais para testar.")
