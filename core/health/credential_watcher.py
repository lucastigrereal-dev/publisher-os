"""
Credential watcher — verifica saúde de todas as credenciais e serviços externos.
"""
import asyncio
import logging
import os
from dataclasses import dataclass
from enum import Enum
from typing import Dict

logger = logging.getLogger(__name__)

class HealthStatus(str, Enum):
    OK = "ok"
    DEGRADED = "degraded"
    DOWN = "down"

@dataclass
class ServiceHealth:
    service: str
    status: HealthStatus
    latency_ms: float = 0.0
    detail: str = ""

class CredentialWatcher:
    """Verifica disponibilidade e autenticidade de todos os serviços críticos."""

    async def _check_redis(self) -> ServiceHealth:
        import time
        try:
            import redis
            t0 = time.time()
            r = redis.Redis(host="redis", port=6379, decode_responses=True)
            r.ping()
            return ServiceHealth("redis", HealthStatus.OK, (time.time()-t0)*1000)
        except Exception as e:
            return ServiceHealth("redis", HealthStatus.DOWN, detail=str(e))

    async def _check_litellm(self) -> ServiceHealth:
        import time
        try:
            import httpx
            t0 = time.time()
            litellm_key = os.environ.get("LITELLM_MASTER_KEY", "sk-pub-os-UwN4DEcTMMzB6SxxSaJpaj")
            r = httpx.get("http://litellm:4000/health", timeout=5, headers={"Authorization": f"Bearer {litellm_key}"})
            ms = (time.time()-t0)*1000
            if r.status_code == 200:
                return ServiceHealth("litellm", HealthStatus.OK, ms)
            return ServiceHealth("litellm", HealthStatus.DEGRADED, ms, f"HTTP {r.status_code}")
        except Exception as e:
            return ServiceHealth("litellm", HealthStatus.DOWN, detail=str(e))

    async def _check_ollama(self) -> ServiceHealth:
        import time
        try:
            import httpx
            t0 = time.time()
            r = httpx.get("http://ollama:11434/api/tags", timeout=5)
            ms = (time.time()-t0)*1000
            if r.status_code == 200:
                models = r.json().get("models", [])
                return ServiceHealth("ollama", HealthStatus.OK, ms, f"{len(models)} models")
            return ServiceHealth("ollama", HealthStatus.DEGRADED, ms, f"HTTP {r.status_code}")
        except Exception as e:
            return ServiceHealth("ollama", HealthStatus.DOWN, detail=str(e))

    async def _check_supabase(self) -> ServiceHealth:
        import time
        try:
            import psycopg2
            t0 = time.time()
            conn = psycopg2.connect(
                host="supabase-db", port=5432,
                user="postgres", password="r3UQy0fpwfIUXYLOFNTT3mD", dbname="postgres",
                connect_timeout=5
            )
            conn.close()
            return ServiceHealth("supabase", HealthStatus.OK, (time.time()-t0)*1000)
        except Exception as e:
            return ServiceHealth("supabase", HealthStatus.DOWN, detail=str(e))

    async def check_all(self) -> Dict[str, ServiceHealth]:
        results = await asyncio.gather(
            self._check_redis(),
            self._check_litellm(),
            self._check_ollama(),
            self._check_supabase(),
            return_exceptions=True
        )
        out: Dict[str, ServiceHealth] = {}
        for r in results:
            if isinstance(r, ServiceHealth):
                out[r.service] = r
            elif isinstance(r, Exception):
                logger.error(f"Health check error: {r}")
        return out

    def check_all_sync(self) -> Dict[str, ServiceHealth]:
        return asyncio.run(self.check_all())
