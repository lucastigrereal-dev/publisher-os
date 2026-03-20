"""Publisher OS — Repost Analyzer: analisa video baixado com LLM."""
import os
import json
from litellm import completion

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-pub-os-UwN4DEcTMMzB6SxxSaJpaj")


class Analyzer:
    def analyze(self, metadata: dict) -> dict:
        """Analisa metadata do video e retorna tema, hooks, CTAs."""
        prompt = f"""Analise este video:
Titulo: {metadata.get('title','')}
Descricao: {metadata.get('description','')[:500]}
Tags: {metadata.get('tags',[])}
Views: {metadata.get('view_count',0)}
Likes: {metadata.get('like_count',0)}

Retorne JSON com: tema, nicho, hooks (3 ganchos fortes), ctas (3 call-to-actions), tom (tom de voz)."""

        try:
            resp = completion(
                model="openai/local-fast",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": "Analista de conteudo viral. Responda APENAS JSON."},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                max_tokens=500,
            )
            return {"status": "success", "analysis": json.loads(resp.choices[0].message.content.strip())}
        except Exception as e:
            return {"status": "error", "message": str(e)[:300]}
