"""Publisher OS — Skill: motion_effects
Aplica efeitos cinematográficos via FFmpeg: zoom, ken burns, fade, speed ramp, transitions.
"""
import os
import subprocess
import logging
import tempfile
import re
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

STORAGE_PATH = os.environ.get("STORAGE_PATH", "/app/storage/assets")


def _run_ffmpeg(args: list, timeout: int = 120) -> Dict[str, Any]:
    cmd = ["ffmpeg", "-y"] + args
    logger.info(f"FFmpeg: {' '.join(cmd[:8])}...")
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


def _get_duration(file_path: str) -> float:
    """Get video/audio duration in seconds."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", file_path],
            capture_output=True, text=True, timeout=15,
        )
        return float(result.stdout.strip())
    except Exception:
        return 10.0


def _output_path(input_path: str, suffix: str) -> str:
    p = Path(input_path)
    return str(p.parent / f"{p.stem}_{suffix}{p.suffix}")


class MotionEffects:

    def apply(
        self,
        file_path: str,
        effect: str = "fade",
        params: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        params = params or {}
        if not os.path.exists(file_path):
            return {"success": False, "error": f"File not found: {file_path}"}

        method = getattr(self, f"_effect_{effect}", None)
        if not method:
            supported = ["zoom_in", "ken_burns", "fade", "fade_in", "fade_out", "speed_ramp", "transition_slide"]
            return {"success": False, "error": f"Unknown effect '{effect}'. Supported: {supported}"}

        return method(file_path, params)

    def _effect_zoom_in(self, file_path: str, params: dict) -> Dict[str, Any]:
        out = _output_path(file_path, "zoom_in")
        w = params.get("width", 1080)
        h = params.get("height", 1920)
        zoom_speed = params.get("zoom_speed", 0.001)
        zoom_max = params.get("zoom_max", 1.5)
        fps = params.get("fps", 25)
        duration = params.get("duration", 125)
        vf = (
            f"zoompan=z='min(zoom+{zoom_speed},{zoom_max})'"
            f":d={duration}"
            f":x='iw/2-(iw/zoom/2)'"
            f":y='ih/2-(ih/zoom/2)'"
            f":s={w}x{h}:fps={fps}"
        )
        r = _run_ffmpeg(["-i", file_path, "-vf", vf, "-c:a", "copy", out])
        return {**r, "output_path": out if r["success"] else None, "effect": "zoom_in"}

    def _effect_ken_burns(self, file_path: str, params: dict) -> Dict[str, Any]:
        out = _output_path(file_path, "ken_burns")
        w = params.get("width", 1080)
        h = params.get("height", 1920)
        fps = params.get("fps", 25)
        # Pan left+zoom: classic Ken Burns documentary style
        vf = (
            f"zoompan=z='if(lte(zoom,1.0),1.5,max(1.001,zoom-0.0015))'"
            f":x='if(gte(x,iw/4),x-1,x+1)'"
            f":y='ih/2-(ih/zoom/2)'"
            f":d=250:s={w}x{h}:fps={fps}"
        )
        r = _run_ffmpeg(["-i", file_path, "-vf", vf, "-c:a", "copy", out])
        return {**r, "output_path": out if r["success"] else None, "effect": "ken_burns"}

    def _effect_fade(self, file_path: str, params: dict) -> Dict[str, Any]:
        """Fade in + fade out."""
        duration = _get_duration(file_path)
        fade_dur = params.get("fade_duration", 0.5)
        out = _output_path(file_path, "fade")
        vf = f"fade=t=in:st=0:d={fade_dur},fade=t=out:st={max(0, duration - fade_dur)}:d={fade_dur}"
        r = _run_ffmpeg(["-i", file_path, "-vf", vf, "-c:a", "copy", out])
        return {**r, "output_path": out if r["success"] else None, "effect": "fade"}

    def _effect_fade_in(self, file_path: str, params: dict) -> Dict[str, Any]:
        fade_dur = params.get("fade_duration", 0.5)
        out = _output_path(file_path, "fadein")
        vf = f"fade=t=in:st=0:d={fade_dur}"
        r = _run_ffmpeg(["-i", file_path, "-vf", vf, "-c:a", "copy", out])
        return {**r, "output_path": out if r["success"] else None, "effect": "fade_in"}

    def _effect_fade_out(self, file_path: str, params: dict) -> Dict[str, Any]:
        duration = _get_duration(file_path)
        fade_dur = params.get("fade_duration", 0.5)
        out = _output_path(file_path, "fadeout")
        vf = f"fade=t=out:st={max(0, duration - fade_dur)}:d={fade_dur}"
        r = _run_ffmpeg(["-i", file_path, "-vf", vf, "-c:a", "copy", out])
        return {**r, "output_path": out if r["success"] else None, "effect": "fade_out"}

    def _effect_speed_ramp(self, file_path: str, params: dict) -> Dict[str, Any]:
        """Speed ramp: fast start (2x), normal middle (1x), slow end (0.75x)."""
        out = _output_path(file_path, "speedramp")
        # Use setpts filter for speed variation
        # Fast first 10%, normal middle 80%, slow last 10%
        vf = "setpts=if(lt(T,1),0.5*PTS,if(lt(T,8),PTS,1.33*PTS))"
        af = "atempo=if(lt(t,1),2.0,if(lt(t,8),1.0,0.75))"
        r = _run_ffmpeg(["-i", file_path, "-vf", vf, "-af", "atempo=1.0", out])
        return {**r, "output_path": out if r["success"] else None, "effect": "speed_ramp"}

    def _effect_transition_slide(self, file_path: str, params: dict) -> Dict[str, Any]:
        """Slide transition: requires second_path param."""
        second = params.get("second_path")
        if not second or not os.path.exists(second):
            return {"success": False, "error": "transition_slide requires 'second_path' param with valid path"}

        out = _output_path(file_path, "slide_transition")
        duration = _get_duration(file_path)
        trans_dur = params.get("transition_duration", 0.5)
        offset = max(0, duration - trans_dur)

        # Xfade slide horizontal
        filter_complex = (
            f"[0:v][1:v]xfade=transition=slideleft:duration={trans_dur}:offset={offset}[v];"
            f"[0:a][1:a]acrossfade=d={trans_dur}[a]"
        )
        r = _run_ffmpeg([
            "-i", file_path, "-i", second,
            "-filter_complex", filter_complex,
            "-map", "[v]", "-map", "[a]", out,
        ])
        return {**r, "output_path": out if r["success"] else None, "effect": "transition_slide"}
