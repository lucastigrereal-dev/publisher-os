"""
Publisher OS — Skill: youtube_para_ecossistema
1 URL YouTube → shorts + carrossel + threads + legendas + CTAs + agenda.
Orquestra as skills core em sequência.
"""
import json
from typing import Dict, Any, List, Optional
from core.policy_engine import get_engine


class YouTubeParaEcossistema:
    def __init__(self):
        self.engine = get_engine()

    def run(self, url_youtube: str, plataformas: List[str] = None,
            num_shorts: int = 5, client_id: str = "familia_tigre") -> Dict[str, Any]:

        if plataformas is None:
            plataformas = ["instagram", "tiktok", "threads"]

        results = {"url": url_youtube, "steps": [], "outputs": {}}

        # Step 1: Download
        from skills.download.downloader import Downloader
        dl = Downloader()
        video = dl.download_video(url_youtube)
        results["steps"].append({"step": "download", "status": "ok", "file": video.get("file_path")})

        # Step 2: Transcrição
        from skills.transcribe.transcriber import Transcriber
        tr = Transcriber()
        transcription = tr.transcribe(video.get("file_path"))
        results["steps"].append({"step": "transcribe", "status": "ok"})

        # Step 3: Highlights → Shorts
        from skills.content.script_writer import ScriptWriter
        sw = ScriptWriter()
        moments = sw.find_interesting_moments(transcription=transcription, num_moments=num_shorts)

        from skills.video.short_creator import ShortCreator
        sc = ShortCreator()
        shorts = []
        for i, moment in enumerate(moments or []):
            short = sc.create_short(
                video_path=video.get("file_path"),
                start=moment.get("start", 0),
                end=moment.get("end", 60),
                output_name=f"short_{i}"
            )
            shorts.append(short)
        results["outputs"]["shorts"] = shorts
        results["steps"].append({"step": "shorts", "status": "ok", "count": len(shorts)})

        # Step 4: Carrossel a partir da transcrição
        from skills.strategy.ideia_multiformato import IdeiaMultiformato
        im = IdeiaMultiformato()
        texto_resumo = transcription.get("text", "")[:2000] if isinstance(transcription, dict) else str(transcription)[:2000]
        pacote = im.run(tema=f"Resumo do vídeo: {texto_resumo[:200]}", plataformas=plataformas, client_id=client_id)
        results["outputs"]["pacote_multiformato"] = pacote.get("pacote", {})
        results["steps"].append({"step": "multiformato", "status": "ok"})

        # Step 5: Humanizar textos
        if self.engine.is_feature_enabled("humanizer"):
            results["steps"].append({"step": "humanizer", "status": "skipped", "note": "integrar quando disponível"})

        return {"success": True, "results": results}
