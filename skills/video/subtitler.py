import os
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-subtitler")

class Subtitler:
    """Motor de legendagem utilizando FFmpeg e auto-subtitle."""
    
    def __init__(self, output_dir="storage/outputs/videos"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Verificar se FFmpeg está instalado
        try:
            subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
            logger.info("✅ FFmpeg encontrado.")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error("❌ FFmpeg não encontrado. Instale-o primeiro.")
            raise RuntimeError("FFmpeg não instalado.")

    def burn_subtitles(self, video_path, srt_path, output_name=None):
        """Queima legendas SRT em um vídeo usando FFmpeg."""
        video_path = Path(video_path)
        srt_path = Path(srt_path)
        
        if not output_name:
            output_name = f"{video_path.stem}_subtitled{video_path.suffix}"
        
        output_path = self.output_dir / output_name
        
        logger.info(f"🚀 Queimando legendas de {srt_path} em {video_path}")
        
        command = [
            "ffmpeg", "-y",
            "-i", str(video_path),
            "-vf", f"subtitles={srt_path}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "23",
            "-c:a", "copy",
            str(output_path)
        ]
        
        try:
            subprocess.run(command, capture_output=True, check=True)
            logger.info(f"✅ Legendas queimadas com sucesso: {output_path}")
            return {"status": "success", "file_path": str(output_path)}
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao queimar legendas: {e.stderr.decode()}")
            return {"status": "error", "message": e.stderr.decode()}

    def generate_and_burn_auto_subtitles(self, video_path: str, model: str = "small", task: str = "transcribe", output_name: Optional[str] = None) -> dict:
        """Gera e queima legendas automaticamente em um vídeo usando o auto_subtitle CLI tool."""
        video_path = Path(video_path)
        
        if not output_name:
            output_name = f"{video_path.stem}_auto_subtitled{video_path.suffix}"
        
        output_dir_for_auto_subtitle = self.output_dir / "auto_subtitle_temp"
        output_dir_for_auto_subtitle.mkdir(parents=True, exist_ok=True)

        logger.info(f"🚀 Gerando e queimando legendas automaticamente para {video_path} com modelo {model} e tarefa {task}...")
        
        command = [
            "auto_subtitle",
            str(video_path),
            "-o", str(output_dir_for_auto_subtitle),
            "--model", model,
            "--task", task
        ]

        try:
            subprocess.run(command, capture_output=True, check=True)
            
            # auto_subtitle cria um diretório com o nome do vídeo e coloca o resultado dentro
            generated_video_path = output_dir_for_auto_subtitle / video_path.stem / video_path.name
            final_output_path = self.output_dir / output_name
            
            # Mover o arquivo gerado para o diretório de saída padrão
            if generated_video_path.exists():
                generated_video_path.rename(final_output_path)
                logger.info(f"✅ Legendas geradas e queimadas com sucesso: {final_output_path}")
                return {"status": "success", "file_path": str(final_output_path)}
            else:
                logger.error(f"❌ auto_subtitle não gerou o arquivo esperado em {generated_video_path}")
                return {"status": "error", "message": "Arquivo de saída do auto_subtitle não encontrado."}

        except FileNotFoundError:
            logger.error("❌ O comando 'auto_subtitle' não foi encontrado. Certifique-se de que a ferramenta está instalada e no PATH.")
            return {"status": "error", "message": "Ferramenta 'auto_subtitle' não encontrada."}
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao gerar legendas com auto_subtitle: {e.stderr.decode()}")
            return {"status": "error", "message": e.stderr.decode()}
        finally:
            # Limpar diretório temporário
            if output_dir_for_auto_subtitle.exists():
                import shutil
                shutil.rmtree(output_dir_for_auto_subtitle)

    def generate_srt_from_segments(self, segments, output_path):
        """Gera um arquivo SRT a partir de uma lista de segmentos de transcrição."""
        srt_content = ""
        for i, segment in enumerate(segments):
            start_time = segment["start"]
            end_time = segment["end"]
            text = segment["text"]

            # Formato de tempo SRT: HH:MM:SS,ms
            start_str = str(datetime.utcfromtimestamp(start_time).strftime("%H:%M:%S,%f")[:-3])
            end_str = str(datetime.utcfromtimestamp(end_time).strftime("%H:%M:%S,%f")[:-3])

            srt_content += f"{i + 1}\n"
            srt_content += f"{start_str} --> {end_str}\n"
            srt_content += f"{text}\n\n"
        
        try:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(srt_content)
            logger.info(f"✅ Arquivo SRT gerado com sucesso: {output_path}")
            return {"status": "success", "file_path": str(output_path)}
        except Exception as e:
            logger.error(f"❌ Erro ao gerar arquivo SRT: {e}")
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Exemplo rápido de teste
    import argparse
    parser = argparse.ArgumentParser(description="Teste do Subtitler Skill")
    parser.add_argument("video", help="Caminho do arquivo de vídeo")
    parser.add_argument("srt", nargs="?", help="Caminho do arquivo SRT de legendas (opcional para teste de geração)")
    parser.add_argument("--generate_test_srt", action="store_true", help="Gerar um SRT de teste a partir de segmentos simulados")
    parser.add_argument("--auto_subtitle", action="store_true", help="Usar auto_subtitle para gerar e queimar legendas")
    parser.add_argument("--model", default="small", help="Modelo Whisper para auto_subtitle (e.g., small, medium, large)")
    parser.add_argument("--task", default="transcribe", help="Tarefa para auto_subtitle (e.g., transcribe, translate)")
    args = parser.parse_args()
    
    subtitler = Subtitler()

    if args.auto_subtitle:
        if args.video:
            subtitler.generate_and_burn_auto_subtitles(args.video, model=args.model, task=args.task)
        else:
            print("Por favor, forneça o caminho do vídeo para usar --auto_subtitle.")
    elif args.generate_test_srt:
        test_segments = [
            {"start": 0.0, "end": 2.5, "text": "Este é um teste de legenda."}, 
            {"start": 3.0, "end": 5.8, "text": "As legendas serão queimadas no vídeo."}
        ]
        test_srt_path = Path("storage/outputs/videos/test_generated.srt")
        subtitler.generate_srt_from_segments(test_segments, test_srt_path)
        print(f"SRT de teste gerado em: {test_srt_path}")
    elif args.video and args.srt:
        subtitler.burn_subtitles(args.video, args.srt)
    else:
        print("Por favor, forneça o caminho do vídeo e do SRT, ou use --generate_test_srt ou --auto_subtitle.")
