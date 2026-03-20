"""Publisher OS — Thumbnail Generator: gera thumbnail PNG via Chromium/html2image."""
import os
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

OUTPUT_DIR = Path("/app/storage/outputs/thumbnails")

TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{
  width:1280px; height:720px; overflow:hidden;
  font-family: -apple-system, 'Segoe UI', sans-serif;
  background: linear-gradient(135deg, {color} 0%, {color_dark} 100%);
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  padding:80px;
  position:relative;
}}
.overlay {{
  position:absolute; inset:0;
  background: rgba(0,0,0,0.25);
}}
.content {{
  position:relative; z-index:1; text-align:center;
}}
.title {{
  font-size:72px; font-weight:900; color:#fff;
  line-height:1.1; text-shadow:0 4px 20px rgba(0,0,0,0.4);
  letter-spacing:-2px;
  max-width:900px;
}}
.subtitle {{
  font-size:36px; font-weight:400; color:rgba(255,255,255,0.85);
  margin-top:24px; letter-spacing:0.5px;
}}
.tag {{
  position:absolute; top:40px; left:40px;
  background:rgba(255,255,255,0.15); backdrop-filter:blur(10px);
  border:1px solid rgba(255,255,255,0.3);
  color:#fff; font-size:20px; font-weight:600;
  padding:8px 20px; border-radius:50px; letter-spacing:1px;
}}
</style>
</head>
<body>
<div class="overlay"></div>
<div class="tag">JARVIS • Publisher OS</div>
<div class="content">
  <div class="title">{title}</div>
  {subtitle_html}
</div>
</body>
</html>"""

COLOR_PALETTE = [
    ("#FF6B35", "#C44A1A"),
    ("#007AFF", "#0057CC"),
    ("#34C759", "#208040"),
    ("#FF3B30", "#CC1F14"),
    ("#AF52DE", "#7C2FA8"),
    ("#FF9500", "#CC6E00"),
]


def _color_for_title(title: str):
    idx = sum(ord(c) for c in title) % len(COLOR_PALETTE)
    return COLOR_PALETTE[idx]


class ThumbnailGenerator:
    def generate(self, title: str, subtitle: str = "", color: str = "") -> dict:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        if color:
            primary = color
            dark = color
        else:
            primary, dark = _color_for_title(title)

        subtitle_html = f'<div class="subtitle">{subtitle}</div>' if subtitle else ""
        html = TEMPLATE.format(
            title=title[:80],
            subtitle_html=subtitle_html,
            color=primary,
            color_dark=dark,
        )

        slug = "".join(c if c.isalnum() else "_" for c in title[:30]).strip("_")
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_path = OUTPUT_DIR / f"thumb_{slug}_{ts}.png"

        try:
            from html2image import Html2Image
            hti = Html2Image(
                browser_executable="/usr/bin/chromium",
                output_path=str(OUTPUT_DIR),
                custom_flags=["--no-sandbox", "--disable-dev-shm-usage"],
            )
            hti.screenshot(
                html_str=html,
                save_as=out_path.name,
                size=(1280, 720),
            )
        except Exception as e:
            logger.error(f"html2image failed: {e}")
            return {"success": False, "error": str(e)}

        return {
            "success": True,
            "file_path": str(out_path),
            "title": title,
            "subtitle": subtitle,
            "size": "1280x720",
        }
