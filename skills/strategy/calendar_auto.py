"""Publisher OS — Calendar Auto-Generation: gera calendario editorial semanal."""
import os
import json
import logging
from datetime import datetime, timedelta

from litellm import completion

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

MOCK_TRENDS = [
    "praias nordeste", "serra gaucha inverno", "roteiro com criancas",
    "viagem barata 2026", "destinos feriado"
]

PAGES = [
    "oquecomeremnatal", "ondeirolimpia", "lucastigrereal",
    "afamiliatigrereal", "oinatalrn", "agenteviajabrasil"
]


def _get_trends():
    """Tenta PyTrends, fallback pra mock."""
    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl="pt-BR", tz=180)
        pytrends.build_payload(["viagem familia brasil"], timeframe="now 7-d", geo="BR")
        related = pytrends.related_queries()
        top = related.get("viagem familia brasil", {}).get("top", None)
        if top is not None and len(top) > 0:
            return top["query"].tolist()[:5]
    except Exception as e:
        logger.warning(f"PyTrends failed: {e}")
    return MOCK_TRENDS


class CalendarAuto:
    def generate(self, days: int = 7) -> dict:
        trends = _get_trends()
        start_date = datetime.now().date() + timedelta(days=1)

        prompt = f"""Gere um calendario editorial para {days} dias, 6 paginas Instagram de viagem/familia.

Paginas: {', '.join(PAGES)}
Trends atuais: {', '.join(trends)}
Data inicio: {start_date.isoformat()}

Para CADA dia, gere 2-3 posts distribuidos entre as paginas. Cada post:
- date (YYYY-MM-DD)
- page_name (uma das 6)
- platform: "instagram"
- post_type: reel / carrossel / short / thread
- topic: tema especifico baseado nas trends
- scheduled_time: horario ideal (formato HH:MM, entre 07:00 e 21:00)

Responda APENAS com JSON: {{"calendar": [{{...}}, ...]}}
Gere entre 14-21 posts no total."""

        try:
            resp = completion(
                model="openai/local-fast",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Estrategista de conteudo. Responda APENAS JSON valido."},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                max_tokens=3000,
            )
            raw = json.loads(resp.choices[0].message.content.strip())
            entries = raw.get("calendar", [])
        except Exception as e:
            logger.error(f"Calendar LLM error: {e}")
            return {"success": False, "error": str(e)[:300]}

        # Salvar no Supabase
        saved = 0
        try:
            from core.db import get_db
            conn = get_db()
            cur = conn.cursor()
            # Garante que a tabela existe
            cur.execute("""
                CREATE TABLE IF NOT EXISTS editorial_calendar (
                    id SERIAL PRIMARY KEY,
                    date DATE NOT NULL,
                    platform VARCHAR(50) DEFAULT 'instagram',
                    page_name VARCHAR(100),
                    post_type VARCHAR(50),
                    topic TEXT,
                    status VARCHAR(50) DEFAULT 'draft',
                    scheduled_time TIMESTAMP,
                    created_at TIMESTAMP DEFAULT now()
                )
            """)
            conn.commit()
            for entry in entries:
                date = entry.get("date", start_date.isoformat())
                sched_time = f"{date}T{entry.get('scheduled_time', '10:00')}:00"
                cur.execute(
                    """INSERT INTO editorial_calendar
                       (date, platform, page_name, post_type, topic, status, scheduled_time)
                       VALUES (%s, %s, %s, %s, %s, 'draft', %s)""",
                    (date, entry.get("platform", "instagram"),
                     entry.get("page_name", ""),
                     entry.get("post_type", "reel"),
                     entry.get("topic", ""),
                     sched_time)
                )
                saved += 1
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e:
            logger.error(f"Calendar DB save error: {e}")
            return {"success": False, "error": str(e)[:300], "entries_generated": len(entries)}

        return {
            "success": True,
            "entries": entries,
            "saved": saved,
            "trends_used": trends,
            "date_range": f"{start_date} → {start_date + timedelta(days=days-1)}",
        }
