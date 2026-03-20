"""Publisher OS — Skill: audio_enhancer
Normaliza volume, remove ruído e equaliza voz via FFmpeg.
"""
import os
import subprocess
import logging
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

STORAGE_PATH = os.environ.get("STORAGE_PATH", "/app/storage/assets")


def _run_ffmpeg(args: list, timeout: int = 120) -> Dict[str, Any]:
    cmd = ["ffmpeg", "-y"] + args
    logger.info(f"FFmpeg audio: {' '.join(cmd[:8])}...")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if result.returncode != 0:
            return {"success": False, "error": result.stderr[-500:]}
        return {"success": True}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"FFmpeg timeout after {timeout}s"}
    except FileNotFoundError:
        return {"success": False, "error": "FFmpeg not found — install ffmpeg"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def _output_path(input_path: str, suffix: str) -> str:
    p = Path(input_path)
    ext = p.suffix if p.suffix in (".mp3", ".wav", ".aac", ".m4a", ".ogg", ".flac") else ".mp3"
    return str(p.parent / f"{p.stem}_{suffix}{ext}")


def _video_audio_path(input_path: str) -> str:
    """For video input, target a separate audio output."""
    p = Path(input_path)
    return str(p.parent / f"{p.stem}_enhanced.mp3")


class AudioEnhancer:

    def enhance(
        self,
        file_path: str,
        mode: str = "full_enhance",
        output_path: Optional[str] = None,
    ) -> Dict[str, Any]:
        if not os.path.exists(file_path):
            return {"success": False, "error": f"File not found: {file_path}"}

        method = getattr(self, f"_mode_{mode}", None)
        if not method:
            supported = ["normalize", "denoise", "eq_voice", "full_enhance"]
            return {"success": False, "error": f"Unknown mode '{mode}'. Supported: {supported}"}

        return method(file_path, output_path)

    def _mode_normalize(self, file_path: str, out: Optional[str] = None) -> Dict[str, Any]:
        """EBU R128 loudness normalization: -16 LUFS, -1.5 dBTP, LRA 11."""
        output = out or _output_path(file_path, "norm")
        af = "loudnorm=I=-16:TP=-1.5:LRA=11"
        r = _run_ffmpeg(["-i", file_path, "-af", af, output])
        return {**r, "output_path": output if r["success"] else None, "mode": "normalize"}

    def _mode_denoise(self, file_path: str, out: Optional[str] = None) -> Dict[str, Any]:
        """FFT-based noise reduction: -25 dB noise floor."""
        output = out or _output_path(file_path, "denoise")
        af = "afftdn=nf=-25"
        r = _run_ffmpeg(["-i", file_path, "-af", af, output])
        return {**r, "output_path": output if r["success"] else None, "mode": "denoise"}

    def _mode_eq_voice(self, file_path: str, out: Optional[str] = None) -> Dict[str, Any]:
        """Voice EQ: cut muddiness at 200Hz, boost presence at 3kHz."""
        output = out or _output_path(file_path, "eq_voice")
        af = "equalizer=f=200:t=h:w=200:g=-3,equalizer=f=3000:t=h:w=1000:g=3"
        r = _run_ffmpeg(["-i", file_path, "-af", af, output])
        return {**r, "output_path": output if r["success"] else None, "mode": "eq_voice"}

    def _mode_full_enhance(self, file_path: str, out: Optional[str] = None) -> Dict[str, Any]:
        """Full chain: denoise → EQ voice → normalize (broadcast-ready)."""
        output = out or _output_path(file_path, "enhanced")
        # Chain: noise reduction → voice EQ → loudness normalization
        af = (
            "afftdn=nf=-25,"
            "equalizer=f=200:t=h:w=200:g=-3,"
            "equalizer=f=3000:t=h:w=1000:g=3,"
            "loudnorm=I=-16:TP=-1.5:LRA=11"
        )
        r = _run_ffmpeg(["-i", file_path, "-af", af, output])
        return {**r, "output_path": output if r["success"] else None, "mode": "full_enhance"}

    def enhance_video_audio(
        self,
        video_path: str,
        mode: str = "full_enhance",
    ) -> Dict[str, Any]:
        """Extrai áudio do vídeo, processa, e remonta no vídeo."""
        if not os.path.exists(video_path):
            return {"success": False, "error": f"Video not found: {video_path}"}

        p = Path(video_path)
        audio_tmp = str(p.parent / f"{p.stem}_audio_tmp.wav")
        audio_enhanced = str(p.parent / f"{p.stem}_audio_enhanced.wav")
        video_out = str(p.parent / f"{p.stem}_audio_enhanced{p.suffix}")

        # 1. Extract audio
        r = _run_ffmpeg(["-i", video_path, "-vn", "-acodec", "pcm_s16le", audio_tmp])
        if not r["success"]:
            return {"success": False, "error": f"Audio extraction failed: {r['error']}"}

        # 2. Enhance audio
        r2 = self.enhance(audio_tmp, mode, audio_enhanced)
        if not r2["success"]:
            return r2

        # 3. Re-mux enhanced audio into video
        r3 = _run_ffmpeg([
            "-i", video_path,
            "-i", audio_enhanced,
            "-c:v", "copy",
            "-c:a", "aac",
            "-map", "0:v:0",
            "-map", "1:a:0",
            video_out,
        ])

        # Cleanup temp files
        for tmp in [audio_tmp, audio_enhanced]:
            try:
                os.remove(tmp)
            except Exception:
                pass

        return {
            **r3,
            "output_path": video_out if r3["success"] else None,
            "mode": mode,
            "type": "video_with_enhanced_audio",
        }
