"""Learning loop inicial do ARGOS baseado em post_metrics."""

from __future__ import annotations

from typing import Any, Dict, List

from core.db import query
from intelligence.memory.memory_service import remember


def _fetch_top_patterns(limit: int = 10) -> List[Dict[str, Any]]:
    return (
        query(
            """
        SELECT
          p.id,
          p.caption,
          p.format,
          p.media_type,
          p.published_at,
          sa.name AS account_name,
          pm.reach,
          pm.impressions,
          pm.likes,
          pm.comments,
          pm.shares,
          pm.saves,
          pm.engagement_rate
        FROM posts p
        JOIN social_accounts sa ON sa.id = p.account_id
        JOIN post_metrics pm ON pm.post_id = p.id
        ORDER BY pm.reach DESC, pm.engagement_rate DESC
        LIMIT %s
        """,
            (limit,),
        )
        or []
    )


def _pattern_text(row: Dict[str, Any]) -> str:
    caption = (row.get("caption") or "").strip()
    first_words = " ".join(caption.split()[:6]) if caption else "sem caption"
    return (
        f"Conta: {row.get('account_name', '—')} | "
        f"Formato: {row.get('format', 'single')} | "
        f"Media: {row.get('media_type', 'IMAGE')} | "
        f"Hook inicial: {first_words} | "
        f"Reach: {row.get('reach', 0)} | "
        f"Engajamento: {round(float(row.get('engagement_rate', 0) or 0), 2)}% | "
        f"Saves: {row.get('saves', 0)} | Shares: {row.get('shares', 0)}"
    )


def run_argos_learning_loop(limit: int = 10) -> Dict[str, Any]:
    rows = _fetch_top_patterns(limit=limit)
    saved = 0
    patterns = []

    for row in rows:
        pattern = _pattern_text(row)
        remember(
            content=pattern,
            category="viral_patterns",
            metadata={
                "source": "argos_learning_loop",
                "post_id": str(row.get("id")),
                "format": row.get("format") or "single",
                "media_type": row.get("media_type") or "IMAGE",
                "reach": row.get("reach", 0),
                "engagement_rate": row.get("engagement_rate", 0),
                "saves": row.get("saves", 0),
                "shares": row.get("shares", 0),
            },
        )
        saved += 1
        patterns.append(
            {
                "post_id": str(row.get("id")),
                "reach": row.get("reach", 0),
                "engagement_rate": row.get("engagement_rate", 0),
            }
        )

    return {"count": len(rows), "saved": saved, "patterns": patterns}
