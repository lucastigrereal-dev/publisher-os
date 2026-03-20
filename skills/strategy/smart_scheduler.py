"""Publisher OS — Smart Scheduler: sugere melhor horário de publicação por plataforma."""
import os
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Defaults baseados em pesquisas de engajamento viagem/família BR
DEFAULTS = {
    "instagram": {
        "best_hours": {0: 20, 1: 19, 2: 19, 3: 19, 4: 19, 5: 10, 6: 20},  # seg-dom
        "note": "Pico: 19-21h dias úteis, 10h sábado, 20h domingo",
    },
    "tiktok": {
        "best_hours": {0: 20, 1: 18, 2: 18, 3: 18, 4: 21, 5: 11, 6: 20},
        "note": "Pico: noite dias úteis, 11h sábado",
    },
    "youtube": {
        "best_hours": {0: 17, 1: 17, 2: 17, 3: 17, 4: 18, 5: 10, 6: 15},
        "note": "Pico: tarde/noite dias úteis, manhã sábado",
    },
}

DAY_NAMES_PT = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]


def _query_db(sql, params=None):
    try:
        from core.db import query
        return query(sql, params) or []
    except Exception as e:
        logger.warning(f"DB: {e}")
        return []


class SmartScheduler:
    def best_time(self, platform: str = "instagram") -> dict:
        # Tenta usar dados reais do Supabase
        rows = _query_db(
            """SELECT EXTRACT(DOW FROM published_at)::int as dow,
                      EXTRACT(HOUR FROM published_at)::int as hour,
                      AVG(engagement_rate) as avg_eng
               FROM content_metrics
               WHERE platform = %s AND published_at IS NOT NULL
               GROUP BY dow, hour
               ORDER BY avg_eng DESC
               LIMIT 20""",
            (platform,)
        )

        if rows and len(rows) >= 3:
            best = rows[0]
            dow = int(best.get("dow", 1))
            hour = int(best.get("hour", 19))
            avg_eng = float(best.get("avg_eng", 4.0))
            # Ajusta DOW: psql DOW 0=domingo, 1=segunda...
            day_idx = (dow - 1) % 7
            confidence = "alta" if len(rows) >= 10 else "media"
            source = "supabase"
        else:
            # Fallback para defaults
            plat_defaults = DEFAULTS.get(platform, DEFAULTS["instagram"])
            today = datetime.now().weekday()  # 0=segunda
            # Escolhe próxima segunda-feira ou dia com melhor score
            best_day = max(plat_defaults["best_hours"], key=lambda d: (
                5 if d in [1, 2, 3] else 3 if d in [0, 4] else 1
            ))
            hour = plat_defaults["best_hours"][best_day]
            day_idx = best_day
            avg_eng = 4.2
            confidence = "baixa"
            source = "defaults"

        # Calcula próxima ocorrência
        now = datetime.now()
        days_ahead = (day_idx - now.weekday()) % 7
        if days_ahead == 0 and now.hour >= hour:
            days_ahead = 7
        next_date = now + timedelta(days=days_ahead)
        next_dt = next_date.replace(hour=hour, minute=0, second=0, microsecond=0)

        return {
            "platform": platform,
            "best_day": DAY_NAMES_PT[day_idx],
            "best_hour": f"{hour:02d}:00",
            "next_slot": next_dt.isoformat(),
            "avg_engagement": round(avg_eng, 2),
            "confidence": confidence,
            "source": source,
        }
