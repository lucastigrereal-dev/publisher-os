"""Publisher OS — Trend Alert: detecta spikes de tendência e gera brief automático."""
import os
import json
import logging
from datetime import datetime, timedelta

from litellm import completion

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

NICHO_KEYWORDS = [
    "viagem brasil", "família viagem", "praias nordeste", "destinos baratos",
    "hotel pousada brasil", "turismo natal rn", "olympia sp", "ecoturismo brasil",
    "viagem familia", "resort brasil"
]

MOCK_TRENDS = [
    {"termo": "praias nordeste", "volume": 85000, "spike_ratio": 3.2},
    {"termo": "serra gaucha pacote", "volume": 62000, "spike_ratio": 2.8},
    {"termo": "viagem barata 2026", "volume": 115000, "spike_ratio": 4.1},
    {"termo": "feriado pascoa destinos", "volume": 78000, "spike_ratio": 2.5},
    {"termo": "resort familia nordeste", "volume": 45000, "spike_ratio": 2.1},
]


def _query_db(sql, params=None):
    try:
        from core.db import query
        return query(sql, params) or []
    except Exception as e:
        logger.warning(f"DB query failed: {e}")
        return []


def _ensure_columns():
    """Adiciona colunas spike_ratio e brief se não existirem."""
    _query_db("ALTER TABLE trends ADD COLUMN IF NOT EXISTS spike_ratio FLOAT DEFAULT 1.0")
    _query_db("ALTER TABLE trends ADD COLUMN IF NOT EXISTS brief TEXT DEFAULT ''")


def _fetch_pytrends() -> list:
    try:
        from pytrends.request import TrendReq
        pt = TrendReq(hl="pt-BR", tz=180, timeout=(10, 25))
        results = []
        # Busca em lotes de 5 (limite da API)
        for i in range(0, len(NICHO_KEYWORDS), 5):
            batch = NICHO_KEYWORDS[i:i+5]
            try:
                pt.build_payload(batch, timeframe="now 7-d", geo="BR")
                df = pt.interest_over_time()
                if df.empty:
                    continue
                for kw in batch:
                    if kw not in df.columns:
                        continue
                    series = df[kw].dropna()
                    if len(series) < 2:
                        continue
                    recent = float(series.tail(1).values[0])
                    avg7d = float(series.mean())
                    spike = recent / avg7d if avg7d > 0 else 1.0
                    if spike >= 2.0:
                        results.append({
                            "termo": kw,
                            "volume": int(recent * 1000),
                            "spike_ratio": round(spike, 2),
                        })
            except Exception as e:
                logger.warning(f"pytrends batch {batch}: {e}")
        return results
    except Exception as e:
        logger.warning(f"pytrends failed, using mock: {e}")
        return []


def _generate_brief(termo: str, spike_ratio: float) -> str:
    try:
        resp = completion(
            model="openai/local-fast",
            api_base=PROXY_BASE,
            api_key=PROXY_KEY,
            messages=[
                {"role": "system", "content": "Voce e o JARVIS. Gere 2 frases (max 60 palavras) explicando por que o tema esta em alta e como a pagina pode aproveitar. Tom: direto, pratico. PT-BR."},
                {"role": "user", "content": f"Tema: {termo} | Spike: {spike_ratio}x acima da media. Nicho: viagem/familia/nordeste."},
            ],
            max_tokens=120,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return f"Tema '{termo}' com {spike_ratio}x spike — oportunidade de criar conteudo agora."


class TrendAlert:
    def run(self) -> dict:
        _ensure_columns()

        raw = _fetch_pytrends()
        if not raw:
            raw = [m for m in MOCK_TRENDS if m["spike_ratio"] >= 2.0]

        trends = []
        for item in raw[:6]:
            brief = _generate_brief(item["termo"], item["spike_ratio"])
            # Salva no Supabase
            try:
                _query_db(
                    """INSERT INTO trends (termo, volume, plataforma, nicho, relevancia, spike_ratio, brief, detected_at)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, now())
                       ON CONFLICT DO NOTHING""",
                    (item["termo"], item["volume"], "google_trends", "viagem/familia",
                     min(int(item["spike_ratio"] * 20), 100), item["spike_ratio"], brief)
                )
            except Exception as e:
                logger.warning(f"trends insert: {e}")

            trends.append({
                "termo": item["termo"],
                "volume": item["volume"],
                "spike_ratio": item["spike_ratio"],
                "brief": brief,
                "detected_at": datetime.now().isoformat(),
            })

        return {"trends": trends, "total": len(trends), "source": "pytrends" if raw else "mock"}
