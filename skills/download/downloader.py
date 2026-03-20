#!/usr/bin/env python3
"""
Publisher OS — Downloader Skill (Camada 5: Coleta / Scraping)
Motor principal utilizando yt-dlp para download de vídeos e áudios, com extração avançada de metadados.
"""

import os
import json
import subprocess
import logging
from pathlib import Path
from datetime import datetime

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-downloader")

class Downloader:
    """Motor de download utilizando yt-dlp."""
    
    def __init__(self, output_dir="storage/inputs", cookies_path=None):
        self.output_dir = Path(output_dir)
        self.cookies_path = cookies_path
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Verificar se yt-dlp está instalado
        try:
            subprocess.run(["yt-dlp", "--version"], capture_output=True, check=True)
            logger.info("✅ yt-dlp encontrado.")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error("❌ yt-dlp não encontrado. Instale-o primeiro.")
            raise RuntimeError("yt-dlp não instalado.")

    def _build_command(self, url, output_template, format_selection=None, extract_audio=False):
        command = [
            "yt-dlp",
            "-o", str(self.output_dir / output_template),
            "--print", "after_move:filepath",
            url
        ]
        
        if format_selection:
            command.extend(["-f", format_selection])
        elif extract_audio:
            command.extend(["-x", "--audio-format", "mp3", "--audio-quality", "0"])
        else:
            command.extend(["-f", "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"])

        if self.cookies_path:
            command.extend(["--cookies", str(self.cookies_path)])
            
        return command

    def download_video(self, url, filename_template="%(title)s.%(ext)s", format_selection=None):
        """Baixa o vídeo na melhor qualidade disponível ou formato especificado."""
        logger.info(f"🚀 Iniciando download de vídeo: {url}")
        
        command = self._build_command(url, filename_template, format_selection=format_selection)
            
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            file_path = result.stdout.strip()
            logger.info(f"✅ Vídeo baixado com sucesso: {file_path}")
            return {"status": "success", "file_path": file_path, "url": url}
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro no download do vídeo: {e.stderr}")
            return {"status": "error", "message": e.stderr, "url": url}

    def download_audio(self, url, filename_template="%(title)s.%(ext)s"):
        """Baixa apenas o áudio e converte para MP3."""
        logger.info(f"🚀 Iniciando download de áudio: {url}")
        
        command = self._build_command(url, filename_template, extract_audio=True)
            
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            file_path = result.stdout.strip()
            logger.info(f"✅ Áudio baixado com sucesso: {file_path}")
            return {"status": "success", "file_path": file_path, "url": url}
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro no download do áudio: {e.stderr}")
            return {"status": "error", "message": e.stderr, "url": url}

    def get_metadata(self, url):
        """Extrai metadados completos do vídeo sem baixar."""
        logger.info(f"🔍 Extraindo metadados: {url}")
        
        command = ["yt-dlp", "--dump-json", url]
        if self.cookies_path:
            command.extend(["--cookies", str(self.cookies_path)])
            
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            metadata = json.loads(result.stdout)
            logger.info(f"✅ Metadados extraídos: {metadata.get('title')}")
            return {"status": "success", "metadata": metadata}
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Erro ao extrair metadados: {e.stderr}")
            return {"status": "error", "message": e.stderr}

if __name__ == "__main__":
    # Exemplo rápido de teste
    import argparse
    parser = argparse.ArgumentParser(description="Teste do Downloader Skill")
    parser.add_argument("url", help="URL do vídeo para baixar")
    parser.add_argument("--audio", action="store_true", help="Baixar apenas áudio")
    parser.add_argument("--format", help="Formato de vídeo (ex: bestvideo[ext=mp4]+bestaudio[ext=m4a])")
    args = parser.parse_args()
    
    dl = Downloader()
    if args.audio:
        dl.download_audio(args.url)
    else:
        dl.download_video(args.url, format_selection=args.format)
    
    metadata_result = dl.get_metadata(args.url)
    if metadata_result["status"] == "success":
        print(f"\n--- Metadados ---\n{json.dumps(metadata_result['metadata'], indent=2)}\n")
