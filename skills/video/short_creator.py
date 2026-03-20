#!/usr/bin/env python3
"""
Publisher OS — Short-Form Video Skill (Camadas 6 & 7)
Orquestra a criação de vídeos curtos (Shorts, TikToks, Reels) a partir de vídeos longos ou roteiros.
Integra funcionalidades de yt-dlp, faster-whisper, MoviePy e lógica inspirada no ShortGPT.
"""

import os
import logging
import json
from pathlib import Path
from datetime import datetime

# Importar as skills existentes do Publisher OS
from skills.download.downloader import Downloader
from skills.transcribe.transcriber import Transcriber
from skills.video.clipper import Clipper
from skills.video.subtitler import Subtitler
from skills.content.script_writer import ScriptWriter

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-short-creator")

class ShortCreator:
    """Orquestrador para a criação de vídeos de formato curto."""
    
    def __init__(self, output_base_dir="storage/outputs", temp_dir="storage/temp"):
        self.output_base_dir = Path(output_base_dir)
        self.temp_dir = Path(temp_dir)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        self.downloader = Downloader(output_dir=self.temp_dir)
        self.transcriber = Transcriber(model_size="base") # Pode ser configurável
        self.clipper = Clipper(output_dir=self.output_base_dir / "videos")
        self.subtitler = Subtitler(output_dir=self.output_base_dir / "videos")
        self.script_writer = ScriptWriter() # Para detecção de hooks e roteiros
        
        logger.info("✅ ShortCreator inicializado com dependências de skills.")

    def create_shorts_from_youtube(self, youtube_url, num_shorts=5, language="pt"):
        """Pipeline completo para transformar um vídeo do YouTube em múltiplos shorts."""
        logger.info(f"🚀 Iniciando pipeline YouTube para {num_shorts} Shorts para: {youtube_url}")
        
        # 1. Baixar vídeo e áudio
        download_result = self.downloader.download_video(youtube_url)
        if download_result["status"] == "error":
            return download_result
        video_path = Path(download_result["file_path"])
        
        audio_result = self.downloader.download_audio(youtube_url)
        if audio_result["status"] == "error":
            return audio_result
        audio_path = Path(audio_result["file_path"])

        # 2. Transcrever áudio
        transcription_result = self.transcriber.transcribe(audio_path, language=language)
        if transcription_result["status"] == "error":
            return transcription_result
        full_text = transcription_result["text"]
        segments = transcription_result["segments"]
        
        # Salvar transcrição para referência
        transcription_json_path = self.output_base_dir / "text" / f"{video_path.stem}_transcription.json"
        transcription_json_path.parent.mkdir(parents=True, exist_ok=True)
        self.transcriber.save_as_json(transcription_result, transcription_json_path)

        # 3. Detectar os melhores momentos (hooks) usando LLM
        logger.info(f"🧠 Detectando {num_shorts} melhores momentos para shorts com LLM...")
        hooks_result = self.script_writer.find_interesting_moments(segments, min_clips=num_shorts, max_clips=num_shorts)
        if hooks_result["status"] == "error":
            logger.error(f"❌ Falha ao detectar hooks: {hooks_result['message']}. Usando fallback.")
            # Fallback: usar os segmentos do próprio transcriber como hooks
            potential_hooks = []
            if len(segments) > num_shorts:
                step = len(segments) // num_shorts
                for i in range(num_shorts):
                    segment_index = i * step
                    if segment_index < len(segments):
                        potential_hooks.append({"start": segments[segment_index]["start"], "end": segments[segment_index]["end"], "text": segments[segment_index]["text"], "caption": segments[segment_index]["text"][:100]})
            else:
                potential_hooks = [{
                    "start": seg["start"],
                    "end": seg["end"],
                    "text": seg["text"],
                    "caption": seg["text"][:100]
                } for seg in segments] # Se o vídeo for muito curto, usa todos os segmentos
        else:
            potential_hooks = []
            for clip in hooks_result["clips"]:
                # Converter MM:SS para segundos
                start_parts = list(map(int, clip["start"].split(":")))
                end_parts = list(map(int, clip["end"].split(":")))
                start_seconds = start_parts[0] * 60 + start_parts[1]
                end_seconds = end_parts[0] * 60 + end_parts[1]
                potential_hooks.append({"start": start_seconds, "end": end_seconds, "text": clip["caption"], "caption": clip["caption"]})

        # 4. Cortar, converter e legendar cada short
        generated_shorts = []
        for i, hook in enumerate(potential_hooks):
            start_time = hook["start"]
            end_time = hook["end"]
            
            # Cortar segmento
            clip_result = self.clipper.cut_segment(video_path, start_time, end_time, output_name=f"{video_path.stem}_short_{i+1}.mp4")
            if clip_result["status"] == "error":
                logger.warning(f"❌ Falha ao cortar short {i+1}: {clip_result['message']}")
                continue
            clipped_video_path = Path(clip_result["file_path"])
            
            # Converter para vertical
            vertical_result = self.clipper.convert_to_vertical(clipped_video_path, output_name=f"{video_path.stem}_short_{i+1}_vertical.mp4")
            if vertical_result["status"] == "error":
                logger.warning(f"❌ Falha ao converter short {i+1} para vertical: {vertical_result['message']}")
                continue
            final_video_path = Path(vertical_result["file_path"])
            
            # Gerar arquivo SRT para o segmento
            srt_segments = []
            for seg in segments:
                if seg["start"] >= start_time and seg["end"] <= end_time:
                    # Ajustar timestamps para o novo clipe
                    adjusted_start = seg["start"] - start_time
                    adjusted_end = seg["end"] - start_time
                    srt_segments.append({"start": adjusted_start, "end": adjusted_end, "text": seg["text"]})
            
            srt_path = self.temp_dir / f"{video_path.stem}_short_{i+1}.srt"
            srt_generation_result = self.subtitler.generate_srt_from_segments(srt_segments, srt_path)
            if srt_generation_result["status"] == "error":
                logger.warning(f"❌ Falha ao gerar SRT para short {i+1}: {srt_generation_result['message']}")
                # Continua sem legendas se falhar
                final_video_path_with_subs = final_video_path
            else:
                # Queimar legendas
                subtitled_result = self.subtitler.burn_subtitles(final_video_path, srt_path, output_name=f"{video_path.stem}_short_{i+1}_final.mp4")
                if subtitled_result["status"] == "error":
                    logger.warning(f"❌ Falha ao queimar legendas no short {i+1}: {subtitled_result['message']}")
                    # Continua sem legendas se falhar
                    final_video_path_with_subs = final_video_path
                else:
                    final_video_path_with_subs = Path(subtitled_result["file_path"])

            generated_shorts.append({
                "short_id": f"short_{i+1}",
                "original_segment": {"start": start_time, "end": end_time},
                "video_path": str(final_video_path_with_subs),
                "text_content": hook["caption"]
            })
            
        logger.info(f"✅ Pipeline YouTube para Shorts concluído. {len(generated_shorts)} shorts gerados.")
        return {"status": "success", "shorts": generated_shorts}

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Teste do ShortCreator Skill")
    parser.add_argument("url", help="URL do vídeo do YouTube")
    parser.add_argument("--num_shorts", type=int, default=3, help="Número de shorts a gerar")
    args = parser.parse_args()
    
    creator = ShortCreator()
    result = creator.create_shorts_from_youtube(args.url, args.num_shorts)
    print(json.dumps(result, indent=2, ensure_ascii=False))
