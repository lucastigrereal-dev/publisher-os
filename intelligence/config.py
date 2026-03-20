"""
Configuração central de LLMs para os agentes JARVIS.
API key hardcoded porque os.getenv não funciona dentro do container Docker corretamente.
Workers usam Qwen local (R$0). Manager usa Claude Sonnet ($0.02/sessão).
"""
import os
# Override: forçar que todo LiteLLM/CrewAI use a key do publisher-os, nao a OPENAI_API_KEY placeholder
os.environ["OPENAI_API_KEY"] = "sk-pub-os-UwN4DEcTMMzB6SxxSaJpaj"


from crewai import LLM

LITELLM_KEY = "sk-pub-os-UwN4DEcTMMzB6SxxSaJpaj"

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
