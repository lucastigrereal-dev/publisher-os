"""Publisher OS — Repost Scorer: calcula viral score 0-100 (deterministico, sem LLM)."""
import math


class Scorer:
    def score(self, metrics: dict) -> dict:
        """Score baseado em metricas brutas. Retorna 0-100. Threshold recomendado: 70."""
        views = metrics.get("views", 0)
        likes = metrics.get("likes", 0)
        comments = metrics.get("comments", 0)
        shares = metrics.get("shares", 0)
        hours = metrics.get("hours_online", 168)

        engagement = likes + comments * 2 + shares * 3
        eng_rate = engagement / max(views, 1)
        velocity = views / max(hours, 1)

        # Normalize to 0-100 scale
        eng_score = min(eng_rate * 1000, 100)
        vel_score = min(math.log10(max(velocity, 1)) * 20, 100)
        vol_score = min(math.log10(max(views, 1)) * 15, 100)

        viral_score = round((eng_score * 0.4 + vel_score * 0.3 + vol_score * 0.3), 1)
        viral_score = min(viral_score, 100.0)

        return {
            "viral_score": viral_score,
            "engagement_rate": round(eng_rate * 100, 2),
            "velocity_per_hour": round(velocity, 0),
            "recommendation": "repost" if viral_score >= 70.0 else "skip",
        }
