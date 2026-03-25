"""Metrics sync inicial do ARGOS para posts publicados."""

from __future__ import annotations

import logging
from typing import Any, Dict, List

import httpx

from core.db import query

logger = logging.getLogger("argos.metrics_sync")

GRAPH_API_BASE = "https://graph.facebook.com/v21.0"


def _fetch_candidate_posts(limit: int = 20) -> List[Dict[str, Any]]:
    return (
        query(
            """
        SELECT
          p.id,
          p.account_id,
          p.ig_post_id,
          sa.access_token
        FROM posts p
        JOIN social_accounts sa ON sa.id = p.account_id
        WHERE p.status = 'published'
          AND p.ig_post_id IS NOT NULL
          AND sa.access_token IS NOT NULL
        ORDER BY p.published_at DESC NULLS LAST
        LIMIT %s
        """,
            (limit,),
        )
        or []
    )


async def _fetch_insights(ig_post_id: str, access_token: str) -> Dict[str, Any]:
    metrics = "reach,impressions,likes,comments,saved,shares"
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(
            f"{GRAPH_API_BASE}/{ig_post_id}/insights",
            params={"metric": metrics, "access_token": access_token},
        )
        response.raise_for_status()
        return response.json()


def _normalize_insights(payload: Dict[str, Any]) -> Dict[str, int]:
    values = {
        "reach": 0,
        "impressions": 0,
        "likes": 0,
        "comments": 0,
        "shares": 0,
        "saves": 0,
    }
    for item in payload.get("data", []):
        name = item.get("name")
        value = item.get("values", [{}])[0].get("value", 0)
        if name == "saved":
            values["saves"] = int(value or 0)
        elif name in values:
            values[name] = int(value or 0)
    return values


def _store_metrics(post_id: str, account_id: str, metrics: Dict[str, int]) -> None:
    query(
        """
        INSERT INTO post_metrics (post_id, account_id, reach, impressions, likes, comments, shares, saves)
        VALUES (%s::uuid, %s::uuid, %s, %s, %s, %s, %s, %s)
        """,
        (
            post_id,
            account_id,
            metrics["reach"],
            metrics["impressions"],
            metrics["likes"],
            metrics["comments"],
            metrics["shares"],
            metrics["saves"],
        ),
    )


async def sync_post_metrics(limit: int = 20) -> Dict[str, Any]:
    candidates = _fetch_candidate_posts(limit=limit)
    results = []
    for row in candidates:
        try:
            payload = await _fetch_insights(
                str(row.get("ig_post_id")), str(row.get("access_token"))
            )
            metrics = _normalize_insights(payload)
            _store_metrics(str(row.get("id")), str(row.get("account_id")), metrics)
            results.append({"post_id": row.get("id"), "ok": True, "metrics": metrics})
        except Exception as exc:
            logger.warning("Metrics sync falhou para post %s: %s", row.get("id"), exc)
            results.append({"post_id": row.get("id"), "ok": False, "error": str(exc)})

    return {"count": len(results), "items": results}
