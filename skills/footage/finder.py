"""Publisher OS — Footage Finder: busca B-roll via Pexels API."""
import os
import logging
import requests
from pathlib import Path

logger = logging.getLogger(__name__)


class FootageFinder:
    def __init__(self):
        self.api_key = os.environ.get("PEXELS_API_KEY", "")
        self.output_dir = Path("storage/assets/footage")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def find(self, query: str, num_clips: int = 3) -> dict:
        """Busca e baixa clips de footage via Pexels."""
        return self.find_and_download_footage(query, duration=30, style="", num_clips=num_clips)

    def find_and_download_footage(self, topic: str, duration: int = 30, style: str = "", num_clips: int = 3) -> list:
        """Busca videos no Pexels e baixa."""
        if not self.api_key:
            logger.warning("PEXELS_API_KEY nao configurada")
            return []

        search_query = f"{topic} {style}".strip()
        headers = {"Authorization": self.api_key}
        url = f"https://api.pexels.com/videos/search?query={search_query}&per_page={num_clips}&orientation=landscape"

        try:
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            logger.error(f"Pexels search error: {e}")
            return []

        videos = data.get("videos", [])
        if not videos:
            logger.info(f"Pexels: nenhum video encontrado para '{search_query}'")
            return []

        downloaded = []
        for i, video in enumerate(videos[:num_clips]):
            # Pega o arquivo de menor resolucao (mais rapido pra baixar)
            files = sorted(video.get("video_files", []), key=lambda f: f.get("width", 9999))
            if not files:
                continue

            video_url = files[0]["link"]
            safe_name = topic.replace(" ", "_")[:30]
            out_path = self.output_dir / f"footage_{safe_name}_{i+1}.mp4"

            try:
                r = requests.get(video_url, stream=True, timeout=30)
                r.raise_for_status()
                with open(out_path, "wb") as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        f.write(chunk)
                downloaded.append({
                    "path": str(out_path),
                    "size_kb": round(out_path.stat().st_size / 1024, 1),
                    "pexels_id": video.get("id"),
                    "width": files[0].get("width"),
                    "height": files[0].get("height"),
                })
                logger.info(f"Footage baixado: {out_path} ({downloaded[-1]['size_kb']} KB)")
            except Exception as e:
                logger.error(f"Download footage error: {e}")

        return downloaded
