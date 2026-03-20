"""Publisher OS — Skill: healthcheck
Testa saúde dos serviços Docker e skills críticas."""
import requests
from typing import Dict, Any

class HealthCheck:
    SERVICES = {
        "ollama": "http://ollama:11434/api/tags",
        "litellm": "http://litellm:4000/health",
        "n8n": "http://n8n:5678/healthz",
        "fastapi": "http://publisher-core:8000/health",
        "redis": None,  # check via ping
        "supabase": "http://supabase-db:5432",
    }

    def check_all(self) -> Dict[str, Any]:
        results = {}
        for name, url in self.SERVICES.items():
            if url:
                try:
                    r = requests.get(url, timeout=5)
                    results[name] = {"status": "up" if r.status_code < 400 else "degraded", "code": r.status_code}
                except Exception as e:
                    results[name] = {"status": "down", "error": str(e)}
            else:
                results[name] = {"status": "unknown", "note": "check manually"}
        return {"success": True, "services": results}
