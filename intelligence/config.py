"""
Configuração central de LLMs para os agentes JARVIS.
Workers usam Qwen local (R$0). Manager usa Claude Sonnet ($0.02/sessão).
"""
import os

# LiteLLM master key via env var — set in .env or docker-compose
_LITELLM_KEY = os.environ.get("LITELLM_MASTER_KEY")
if _LITELLM_KEY:
    os.environ["OPENAI_API_KEY"] = _LITELLM_KEY

from crewai import LLM

LITELLM_KEY = os.environ.get("LITELLM_MASTER_KEY", "")

# ═══ LOCAL (95% do uso — custo zero) ═══
qwen_local = LLM(
    model="ollama/qwen2.5:7b",
    base_url="http://ollama:11434",
    temperature=0.7,
    timeout=120
)

# ═══ CLOUD via LiteLLM (já configurado com OpenRouter) ═══
cloud_cheap = LLM(
    model="openai/cloud-cheap",
    base_url="http://litellm:4000/v1",
    api_key=LITELLM_KEY,
    temperature=0.7,
    timeout=60
)

cloud_strong = LLM(
    model="openai/cloud-strong",
    base_url="http://litellm:4000/v1",
    api_key=LITELLM_KEY,
    temperature=0.5,
    timeout=120
)

# ═══ ASSIGNMENTS ═══
WORKER_LLM = qwen_local
MANAGER_LLM = cloud_strong
STRATEGY_LLM = cloud_strong
MEDIUM_LLM = cloud_cheap

# ═══ EMBEDDER (pra memória CrewAI) ═══
EMBEDDER_CONFIG = {
    "provider": "ollama",
    "config": {
        "model": "nomic-embed-text",
        "base_url": "http://ollama:11434"
    }
}
