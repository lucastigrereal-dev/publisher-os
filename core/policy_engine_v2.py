"""
Policy Engine v2 — roteamento LLM com budget diário e fallback.
Substitui o roteamento estático por dificuldade.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Optional
import redis
import time
import logging
import os

logger = logging.getLogger(__name__)
r = redis.Redis(host="redis", port=6379, decode_responses=True)

class Difficulty(Enum):
    TRIVIAL = 1   # hooks simples, formatação
    EASY = 2      # captions, humanização
    MEDIUM = 3    # scripts, carrosséis
    HARD = 4      # estratégia, análise
    CRITICAL = 5  # decisões criativas, planejamento

@dataclass
class ModelPolicy:
    name: str
    model_id: str
    cost_per_1k: float  # USD por 1K tokens
    avg_latency_ms: float
    max_daily_usd: float  # 0 = sem limite (local)
    priority: int

MODELS = [
    ModelPolicy("local-fast",    "ollama/qwen2.5:7b",       0.0,    200,   0,     1),
    ModelPolicy("cloud-cheap",   "openai/cloud-cheap",      0.001,  2700,  2.0,   2),
    ModelPolicy("cloud-fast",    "openai/cloud-fast",       0.001,  1100,  2.0,   3),
    ModelPolicy("cloud-strong",  "openai/cloud-strong",     0.02,   1500,  5.0,   4),
    ModelPolicy("cloud-gpt",     "openai/cloud-gpt",        0.01,   1800,  3.0,   5),
    ModelPolicy("cloud-gemini",  "openai/cloud-gemini",     0.01,   2000,  3.0,   6),
    ModelPolicy("cloud-max",     "openai/cloud-max",        0.10,   4000,  1.0,   7),
]

CANDIDATE_MAP = {
    Difficulty.TRIVIAL:  ["local-fast"],
    Difficulty.EASY:     ["local-fast", "cloud-cheap"],
    Difficulty.MEDIUM:   ["cloud-cheap", "cloud-fast", "local-fast"],
    Difficulty.HARD:     ["cloud-strong", "cloud-fast", "cloud-cheap"],
    Difficulty.CRITICAL: ["cloud-strong", "cloud-max", "cloud-gpt"],
}

SKILL_DIFFICULTY = {
    "hook_generator": Difficulty.EASY,
    "caption_writer": Difficulty.EASY,
    "caption_optimizer": Difficulty.EASY,
    "humanizer": Difficulty.EASY,
    "script_writer": Difficulty.MEDIUM,
    "carousel_generator": Difficulty.MEDIUM,
    "seo_optimizer": Difficulty.EASY,
    "comment_responder": Difficulty.EASY,
    "creative_director": Difficulty.HARD,
    "brand_guard": Difficulty.HARD,
    "ceo_assistant": Difficulty.CRITICAL,
    "project_manager": Difficulty.MEDIUM,
    "smart_scheduler": Difficulty.EASY,
    "trends_discovery": Difficulty.TRIVIAL,
    "trend_alert": Difficulty.TRIVIAL,
    "audio_enhancer": Difficulty.TRIVIAL,
    "motion_effects": Difficulty.TRIVIAL,
    "ad_booster": Difficulty.MEDIUM,
}


def select_model(skill_name: str = "", difficulty: Difficulty = None, force_local: bool = False) -> str:
    """Seleciona modelo com verificação de budget diário."""
    if force_local:
        return "ollama/qwen2.5:7b"

    if not difficulty and skill_name:
        difficulty = SKILL_DIFFICULTY.get(skill_name, Difficulty.EASY)
    elif not difficulty:
        difficulty = Difficulty.EASY

    today_key = f"llm_cost:{time.strftime('%Y-%m-%d')}"
    candidates = CANDIDATE_MAP.get(difficulty, ["local-fast"])

    for model_name in candidates:
        model = next((m for m in MODELS if m.name == model_name), None)
        if not model:
            continue

        # Local sempre disponível
        if model.max_daily_usd == 0:
            return model.model_id

        # Checar budget diário
        try:
            spent = float(r.hget(today_key, model.name) or 0)
            if spent < model.max_daily_usd:
                return model.model_id
            else:
                logger.warning(f"[POLICY] {model.name} budget esgotado (${spent:.2f}/${model.max_daily_usd})")
        except Exception:
            return model.model_id  # Se Redis falhar, libera

    return "ollama/qwen2.5:7b"  # Fallback final


def record_cost(model_name: str, cost_usd: float):
    """Registra custo no Redis pra controle de budget."""
    today_key = f"llm_cost:{time.strftime('%Y-%m-%d')}"
    try:
        r.hincrbyfloat(today_key, model_name, cost_usd)
        r.expire(today_key, 86400 * 2)  # TTL 2 dias
    except Exception as e:
        logger.warning(f"[POLICY] Failed to record cost: {e}")


def get_daily_spend() -> dict:
    """Retorna gasto do dia por modelo."""
    today_key = f"llm_cost:{time.strftime('%Y-%m-%d')}"
    try:
        data = r.hgetall(today_key)
        return {k: float(v) for k, v in data.items()}
    except Exception:
        return {}


def get_model_recommendation(skill_name: str, mode: str = "BALANCED") -> dict:
    """Endpoint-friendly: retorna recomendação com justificativa."""
    difficulty = SKILL_DIFFICULTY.get(skill_name, Difficulty.EASY)
    model_id = select_model(skill_name=skill_name)
    model = next((m for m in MODELS if m.model_id == model_id), MODELS[0])
    daily = get_daily_spend()

    return {
        "skill": skill_name,
        "difficulty": difficulty.name,
        "model": model.name,
        "model_id": model_id,
        "cost_per_1k": model.cost_per_1k,
        "daily_spent": daily.get(model.name, 0),
        "daily_limit": model.max_daily_usd,
        "mode": mode
    }
