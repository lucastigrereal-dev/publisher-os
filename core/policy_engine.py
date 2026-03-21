"""
Publisher OS — Policy Engine
Decide qual modelo, skill e modo de custo usar para cada job.
Consulta config/models.yaml e skills-registry.yaml.
"""
import os
import json
import yaml
from typing import Optional, Dict, Any
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

class PolicyEngine:
    def __init__(self):
        self.models_config = self._load_yaml("config/models.yaml")
        self.registry = self._load_yaml("skills-registry.yaml")
        self.flags = self._load_yaml("config/feature_flags.yaml")
        self.slos = self._load_yaml("config/skill_slos.yaml")
        self.active_mode = self.models_config.get("active_mode", "BALANCED")

    def _load_yaml(self, path: str) -> dict:
        full = BASE_DIR / path
        if full.exists():
            with open(full, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    def get_mode(self) -> dict:
        return self.models_config.get("modes", {}).get(self.active_mode, {})

    # Map abstract model names to real LiteLLM-routable model names
    MODEL_MAP = {
        "local-fast": "cloud-cheap",
        "local-strong": "cloud-cheap",
        "cloud-cheap": "cloud-cheap",
        "cloud-strong": "cloud-strong",
        "cloud-fast": "cloud-cheap",
    }

    def choose_model(self, task_type: str, force_mode: Optional[str] = None) -> str:
        mode_name = force_mode or self.active_mode
        mode = self.models_config.get("modes", {}).get(mode_name, {})
        routing = self.models_config.get("routing_rules", {})

        easy_tasks = routing.get("easy", {}).get("tasks", [
            "hashtag", "caption", "hook", "resumo", "legenda"
        ])
        hard_tasks = routing.get("hard", {}).get("tasks", [
            "roteiro_completo", "storytelling", "analise_profunda", "arquitetura"
        ])

        if task_type in easy_tasks:
            raw = mode.get("default_model", "local-fast")
        elif task_type in hard_tasks:
            if mode.get("allow_cloud", False):
                raw = "cloud-strong"
            else:
                raw = mode.get("fallback", mode.get("default_model", "local-strong"))
        else:
            raw = mode.get("default_model", "local-strong")

        return self.MODEL_MAP.get(raw, "cloud-cheap")

    def is_skill_available(self, skill_name: str) -> bool:
        skills = self.registry.get("skills", [])
        for s in skills:
            if s.get("name") == skill_name:
                lifecycle = s.get("lifecycle", "experimental")
                if lifecycle == "production":
                    return True
                if lifecycle == "beta" and self.active_mode in ("BALANCED", "PREMIUM"):
                    return True
                if lifecycle == "experimental" and self.active_mode == "PREMIUM":
                    return True
                return False
        return False

    def get_skill_config(self, skill_name: str) -> Optional[dict]:
        for s in self.registry.get("skills", []):
            if s.get("name") == skill_name:
                return s
        return None

    def get_slo(self, skill_name: str) -> dict:
        return self.slos.get("skills", {}).get(skill_name, {
            "max_latency_sec": 60,
            "max_retries": 3,
            "max_cost_usd": 0.10
        })

    def is_feature_enabled(self, feature: str) -> bool:
        return self.flags.get("features", {}).get(feature, {}).get("enabled", False)

    def get_fallback_skill(self, skill_name: str) -> Optional[str]:
        config = self.get_skill_config(skill_name)
        if config:
            return config.get("fallback")
        return None

    def estimate_cost(self, skill_name: str, input_tokens: int = 500) -> float:
        config = self.get_skill_config(skill_name)
        if not config:
            return 0.0
        model = self.choose_model(config.get("task_type", "caption"))
        costs = {
            "local-fast": 0.0,
            "local-strong": 0.0,
            "cloud-fast": 0.0001 * (input_tokens / 1000),
            "cloud-strong": 0.003 * (input_tokens / 1000)
        }
        return costs.get(model, 0.01)

    def should_downgrade(self, daily_spent: float) -> bool:
        budget = self.models_config.get("daily_budget_usd", 1.0)
        return daily_spent >= budget * 0.8

    def get_client_config(self, client_id: str) -> dict:
        path = BASE_DIR / "clients" / client_id / "editorial.yaml"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}


# Singleton
_engine = None

def get_engine() -> PolicyEngine:
    global _engine
    if _engine is None:
        _engine = PolicyEngine()
    return _engine


# ═══════════════════════════════════════════════════════════════
# Roteamento por dificuldade (module-level, sem YAML dependency)
# ═══════════════════════════════════════════════════════════════

ROUTING_RULES = {
    "easy": {
        "tasks": [
            "hook", "caption", "title", "hashtags", "legenda",
            "cta", "emoji", "adapt", "translate", "summarize_short",
            "hashtag", "resumo", "tts", "download",
        ],
        "model": "local-fast",
        "description": "Qwen local R$0",
        "fallback": "cloud-cheap",
    },
    "medium": {
        "tasks": [
            "script_30s", "carousel_5slides", "seo", "comment_reply",
            "brand_check", "humanize", "newsletter_section",
            "trend_brief", "repost_adapt", "multi_copy",
            "roteiro_30s", "carrossel", "audio_briefing",
        ],
        "model": "cloud-cheap",
        "description": "DeepSeek V3 ~$0.001",
        "fallback": "cloud-fast",
    },
    "hard": {
        "tasks": [
            "script_complete", "carousel_10slides", "creative_brief",
            "analysis", "performance_report", "weekly_wrap",
            "campaign_strategy", "competitor_analysis",
            "viral_score_deep", "content_calendar_week",
            "roteiro_completo", "storytelling", "analise_profunda",
        ],
        "model": "cloud-strong",
        "description": "Claude Sonnet ~$0.02",
        "fallback": "cloud-gpt",
    },
    "critical": {
        "tasks": [
            "strategic_plan", "monthly_calendar", "campaign_brief",
            "agent_decision", "crew_manager", "brand_overhaul",
            "quarterly_review", "audience_deep_analysis", "arquitetura",
        ],
        "model": "cloud-max",
        "description": "Claude Opus ~$0.10",
        "fallback": "cloud-strong",
    },
}

# skill_name → dificuldade
SKILL_DIFFICULTY_MAP = {
    # Easy (Qwen local)
    "hook_generator": "easy",
    "caption_writer": "easy",
    "cta_generator": "easy",
    "hashtag_researcher": "easy",
    "humanizer": "easy",
    "content_adapter": "easy",
    "seo_optimizer": "easy",
    "comment_responder": "easy",
    # Medium (DeepSeek)
    "script_writer": "medium",
    "carousel_generator": "medium",
    "brand_guard": "medium",
    "repost_cataloger": "medium",
    "multi_copy_generator": "medium",
    "trend_brief_generator": "medium",
    "caption_optimizer": "medium",
    "audio_enhancer": "medium",
    "motion_effects": "medium",
    "ideia_multiformato": "medium",
    # Hard (Claude Sonnet)
    "creative_director": "hard",
    "performance_analyst": "hard",
    "weekly_wrap": "hard",
    "competitor_analyst": "hard",
    "viral_score_calculator": "hard",
    "calendar_auto": "hard",
    "ad_booster": "hard",
    "project_manager": "hard",
    "short_faceless": "hard",
    # Critical (Claude Opus)
    "ceo_assistant": "critical",
}

_MODEL_COSTS = {
    "local-fast": 0.0,
    "cloud-cheap": 0.001,
    "cloud-fast": 0.001,
    "cloud-strong": 0.02,
    "cloud-gpt": 0.01,
    "cloud-gemini": 0.01,
    "cloud-max": 0.10,
}


def choose_model(
    task_type: Optional[str] = None,
    skill_name: Optional[str] = None,
    force_model: Optional[str] = None,
    mode: str = "BALANCED",
) -> dict:
    """Escolhe o modelo ideal. Retorna dict com model, difficulty, description, fallback."""
    if force_model:
        return {"model": force_model, "difficulty": "forced", "description": f"Forçado: {force_model}", "fallback": None}

    # Por skill_name (mais preciso)
    if skill_name and skill_name in SKILL_DIFFICULTY_MAP:
        difficulty = SKILL_DIFFICULTY_MAP[skill_name]
        if mode == "LOW_COST" and difficulty in ("hard", "critical"):
            difficulty = {"hard": "medium", "critical": "hard"}[difficulty]
        elif mode == "PREMIUM" and difficulty in ("easy", "medium"):
            difficulty = {"easy": "medium", "medium": "hard"}[difficulty]
        rule = ROUTING_RULES[difficulty]
        return {"model": rule["model"], "difficulty": difficulty, "description": rule["description"], "fallback": rule["fallback"]}

    # Por task_type
    if task_type:
        for difficulty, rule in ROUTING_RULES.items():
            if task_type.lower() in rule["tasks"]:
                return {"model": rule["model"], "difficulty": difficulty, "description": rule["description"], "fallback": rule["fallback"]}

    return {"model": "local-fast", "difficulty": "easy", "description": "Default: Qwen local R$0", "fallback": "cloud-cheap"}


def get_model_cost_estimate(model_name: str) -> float:
    return _MODEL_COSTS.get(model_name, 0.01)


def list_available_models() -> list:
    return [
        {"name": "local-fast",   "provider": "Ollama/Qwen2.5:7b",         "cost": "R$0",     "use": "95% do dia a dia"},
        {"name": "cloud-cheap",  "provider": "DeepSeek V3 (OpenRouter)",   "cost": "~$0.001", "use": "Roteiros, carrossel"},
        {"name": "cloud-fast",   "provider": "Llama 3.3 70B (OpenRouter)", "cost": "~$0.001", "use": "Backup rápido"},
        {"name": "cloud-strong", "provider": "Claude Sonnet 4 (OpenRouter)","cost": "~$0.02",  "use": "Decisões criativas"},
        {"name": "cloud-gpt",    "provider": "GPT-4o (OpenRouter)",        "cost": "~$0.01",  "use": "Alternativa Sonnet"},
        {"name": "cloud-gemini", "provider": "Gemini 2.5 Pro (OpenRouter)", "cost": "~$0.01",  "use": "Multimodal"},
        {"name": "cloud-max",    "provider": "Claude Opus 4 (OpenRouter)",  "cost": "~$0.10",  "use": "Só planejamento"},
    ]
