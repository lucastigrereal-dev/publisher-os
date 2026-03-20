"""
Viral Predictor — prevê engagement ANTES de publicar.
Usa features simples (sem ML pesado) até ter dados reais pra treinar.
Com 100+ posts: treina modelo real com scikit-learn.
"""
import json
import logging
import re
from datetime import datetime
from typing import Optional

logger = logging.getLogger("viral_predictor")

# ═══ FEATURES ═══

def extract_features(hook: str, body: str, page_id: str, format_type: str,
                     hour: int = None, day_of_week: int = None) -> dict:
    """Extrai features do conteúdo pra previsão."""
    now = datetime.now()
    if hour is None:
        hour = now.hour
    if day_of_week is None:
        day_of_week = now.weekday()

    text = f"{hook} {body}"

    return {
        # Temporal
        "hour": hour,
        "day_of_week": day_of_week,
        "is_weekend": 1 if day_of_week >= 5 else 0,
        "is_golden_hour": 1 if hour in [6, 7, 12, 13, 14, 18, 19, 20, 21] else 0,

        # Hook
        "hook_length": len(hook),
        "hook_has_number": 1 if any(c.isdigit() for c in hook) else 0,
        "hook_has_question": 1 if "?" in hook else 0,
        "hook_has_exclamation": 1 if "!" in hook else 0,
        "hook_word_count": len(hook.split()),

        # Body
        "body_length": len(body),
        "body_word_count": len(body.split()),
        "emoji_count": len(re.findall(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F900-\U0001F9FF]', text)),
        "hashtag_count": text.count("#"),
        "has_cta": 1 if any(w in text.lower() for w in ["salve", "compartilhe", "comente", "siga", "link"]) else 0,

        # Formato
        "is_reel": 1 if format_type in ("reel", "reel_caption") else 0,
        "is_carrossel": 1 if format_type == "carrossel" else 0,

        # Página (one-hot simplificado)
        "is_afamilia": 1 if "afamilia" in page_id else 0,
        "is_agenteviaja": 1 if "agenteviaja" in page_id else 0,

        # Anti-IA patterns
        "has_cliches": 1 if any(c in text.lower() for c in ["incrível", "surpreendente", "você sabia", "top 10", "não vai acreditar", "confira"]) else 0,
    }


def predict_engagement(hook: str, body: str, page_id: str, format_type: str,
                       hour: int = None, day_of_week: int = None) -> dict:
    """
    Prediz engagement estimado. Fase 1: heurística baseada em padrões conhecidos.
    Fase 2 (após 100+ posts): modelo treinado.
    """
    features = extract_features(hook, body, page_id, format_type, hour, day_of_week)

    # ═══ FASE 1: Heurística (até ter dados pra ML) ═══
    score = 50.0  # Base

    # Hook forte
    if features["hook_has_question"]:
        score += 8  # Perguntas geram curiosidade
    if features["hook_has_number"]:
        score += 6  # Números específicos performam melhor
    if 5 <= features["hook_word_count"] <= 12:
        score += 5  # Hook conciso
    elif features["hook_word_count"] > 20:
        score -= 10  # Hook longo demais

    # Golden hour
    if features["is_golden_hour"]:
        score += 7

    # Emojis moderados
    if 1 <= features["emoji_count"] <= 5:
        score += 3
    elif features["emoji_count"] > 10:
        score -= 5

    # CTA presente
    if features["has_cta"]:
        score += 5

    # Anti-padrões
    if features["has_cliches"]:
        score -= 12  # Penaliza clichês de IA

    # Formato bonus
    if features["is_reel"]:
        score += 5  # Reels têm mais alcance

    # Hashtags
    if 3 <= features["hashtag_count"] <= 5:
        score += 3
    elif features["hashtag_count"] > 15:
        score -= 5

    score = max(0, min(100, score))

    # Classificação
    if score >= 75:
        prediction = "VIRAL_POTENTIAL"
        confidence = "high"
    elif score >= 60:
        prediction = "GOOD"
        confidence = "medium"
    elif score >= 40:
        prediction = "AVERAGE"
        confidence = "medium"
    else:
        prediction = "LOW"
        confidence = "low"

    return {
        "predicted_engagement": round(score, 1),
        "prediction": prediction,
        "confidence": confidence,
        "features": features,
        "recommendations": _get_recommendations(features, score),
    }


def _get_recommendations(features: dict, score: float) -> list:
    """Sugestões acionáveis baseadas nas features."""
    recs = []
    if not features["hook_has_question"] and not features["hook_has_number"]:
        recs.append("Adicione pergunta ou número no hook pra aumentar curiosidade")
    if features["has_cliches"]:
        recs.append("Remova clichês como 'incrível', 'surpreendente' — parecem IA")
    if not features["is_golden_hour"]:
        recs.append("Considere publicar no golden hour (6-7h, 12-14h, 18-21h)")
    if not features["has_cta"]:
        recs.append("Adicione CTA claro (salve, compartilhe, comente)")
    if features["emoji_count"] == 0:
        recs.append("Adicione 2-3 emojis relevantes")
    if features["hook_word_count"] > 15:
        recs.append(f"Hook com {features['hook_word_count']} palavras — encurte pra 8-12")
    return recs


# ═══ FASE 2: ML real (futuro — quando tiver dados) ═══

def train_model_from_history():
    """Treina modelo com dados reais do Supabase. Rodar quando tiver 100+ posts."""
    try:
        from sklearn.ensemble import GradientBoostingRegressor
        from sklearn.model_selection import train_test_split
        import numpy as np
        import psycopg2

        conn = psycopg2.connect(host="supabase-db", port=5432, user="postgres", password="r3UQy0fpwfIUXYLOFNTT3mD", dbname="postgres")
        cur = conn.cursor()
        cur.execute("""
            SELECT o.metadata->>'hook', o.metadata->>'body', o.metadata->>'page',
                   o.metadata->>'format', cm.engagement_rate
            FROM outputs o JOIN content_metrics cm ON cm.output_id = o.id
            WHERE cm.engagement_rate IS NOT NULL LIMIT 500
        """)
        rows = cur.fetchall()
        conn.close()

        if len(rows) < 100:
            return {"status": "insufficient_data", "count": len(rows), "min_required": 100}

        X, y = [], []
        for hook, body, page, fmt, eng in rows:
            features = extract_features(hook or "", body or "", page or "", fmt or "")
            X.append(list(features.values()))
            y.append(float(eng))

        X, y = np.array(X), np.array(y)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

        model = GradientBoostingRegressor(n_estimators=100, max_depth=4)
        model.fit(X_train, y_train)
        score = model.score(X_test, y_test)

        import pickle
        with open("/app/intelligence/ml/viral_model.pkl", "wb") as f:
            pickle.dump(model, f)

        return {"status": "trained", "r2_score": round(score, 3), "samples": len(rows)}
    except Exception as e:
        return {"status": "error", "error": str(e)}
