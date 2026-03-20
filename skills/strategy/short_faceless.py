"""Publisher OS — Skill: short_faceless_1_clique
Tema → roteiro + TTS + legendas prontas para faceless reel."""
import os
import json
from typing import Dict, Any
from core.policy_engine import get_engine

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")


class ShortFaceless1Clique:
    def __init__(self):
        self.engine = get_engine()

    def run(self, tema: str, estilo_broll: str = "viagem", duracao_max: int = 45) -> Dict[str, Any]:
        results = {"tema": tema, "steps": []}
        safe_name = tema[:25].replace(" ", "_").replace("/", "")

        # 1. Roteiro via LLM
        roteiro_text = tema
        try:
            from skills.content.script_writer import ScriptWriter
            sw = ScriptWriter()
            roteiro = sw.generate_reel_script(tema, tone="dinâmico e viral para viagem")
            status = roteiro.get("status", "error")
            roteiro_text = roteiro.get("content", tema) if status == "success" else tema
            results["steps"].append({
                "step": "roteiro", "status": status,
                "preview": str(roteiro_text)[:400]
            })
        except Exception as e:
            results["steps"].append({"step": "roteiro", "status": "error", "msg": str(e)[:200]})

        # 2. TTS (edge-tts)
        audio_path = None
        try:
            from skills.tts.narrator import Narrator
            narrator = Narrator(voice="masculina")
            tts = narrator.generate_speech(roteiro_text, output_name=f"faceless_{safe_name}.mp3")
            audio_path = tts.get("file_path")
            results["steps"].append({
                "step": "tts", "status": tts.get("status"),
                "file": audio_path
            })
        except Exception as e:
            results["steps"].append({"step": "tts", "status": "error", "msg": str(e)[:200]})

        # 3. SRT legendas
        srt_path = None
        try:
            from skills.video.subtitler import Subtitler
            sub = Subtitler()
            # Quebra o roteiro em frases para gerar legendas
            sentences = [s.strip() for s in roteiro_text.replace("\n", ". ").split(". ") if s.strip()]
            avg_dur = duracao_max / max(len(sentences), 1)
            segs = []
            for i, s in enumerate(sentences[:15]):
                segs.append({"start": i * avg_dur, "end": (i + 1) * avg_dur, "text": s})
            srt_file = f"/app/storage/outputs/videos/faceless_{safe_name}.srt"
            srt_result = sub.generate_srt_from_segments(segs, srt_file)
            srt_path = srt_file if srt_result.get("status") == "success" else None
            results["steps"].append({
                "step": "srt", "status": srt_result.get("status"),
                "segments": len(segs), "file": srt_path
            })
        except Exception as e:
            results["steps"].append({"step": "srt", "status": "error", "msg": str(e)[:200]})

        # 4. Footage — skipped (sem Pexels key)
        results["steps"].append({"step": "footage", "status": "skipped", "reason": "sem PEXELS_API_KEY"})

        # 5. Compose — skipped (sem footage)
        results["steps"].append({"step": "compose", "status": "skipped", "reason": "sem footage"})

        ok_count = sum(1 for s in results["steps"] if s.get("status") == "success")
        results["summary"] = f"{ok_count}/{len(results['steps'])} etapas OK"
        results["entregaveis"] = {
            "roteiro": roteiro_text[:500] if roteiro_text != tema else None,
            "audio": audio_path,
            "srt": srt_path
        }
        return {"success": ok_count >= 2, "results": results}
