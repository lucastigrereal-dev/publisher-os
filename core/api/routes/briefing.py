"""Publisher OS — GET /api/briefing + POST /api/calendar/generate + GET /api/calendar."""

import os
import json
import logging
from fastapi import APIRouter

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["briefing", "calendar"])


# ---------- GET /api/briefing ----------
@router.get("/briefing")
@router.get("/briefing/")
async def get_briefing():
    """Gera briefing matinal com stats das ultimas 24h."""
    from skills.strategy.daily_briefing import DailyBriefing
    db = DailyBriefing()
    return db.generate()


# ---------- POST /api/calendar/generate ----------
@router.post("/calendar/generate")
@router.post("/calendar/generate/")
async def generate_calendar():
    """Gera calendario editorial semanal e salva no Supabase."""
    from skills.strategy.calendar_auto import CalendarAuto
    ca = CalendarAuto()
    return ca.generate(days=7)


# ---------- GET /api/calendar ----------
@router.get("/calendar")
@router.get("/calendar/")
async def list_calendar():
    """Lista entradas do calendario editorial."""
    try:
        from core.db import query
        rows = query(
            """SELECT id::text, date::text, platform, page_name, post_type,
                      topic, status, scheduled_time::text
               FROM editorial_calendar
               ORDER BY date ASC, scheduled_time ASC
               LIMIT 100"""
        )
        return {"calendar": rows or [], "total": len(rows or [])}
    except Exception as e:
        return {"calendar": [], "total": 0, "error": str(e)[:200]}
