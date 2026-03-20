"""Publisher OS — Brand Guard: verifica tom e identidade de marca no conteudo."""
import os
import json
import logging

from litellm import completion

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

REQUIRED_HASHTAGS = ["#viagem", "#família", "#familia", "#brasil", "#turismo"]
FORBIDDEN_WORDS = ["palavrão", "idiota", "burro", "lixo", "merda", "droga", "ódio", "raiva"]

SYSTEM_PROMPT = """Voce e o guardiao de marca do JARVIS — fabrica de conteudo para 6 paginas de viagem/familia brasileiras.

Analise o texto recebido e retorne JSON com:
{
  "approved": bool,
  "score": 0-100,
  "issues": ["lista de problemas encontrados"],
  "suggestions": ["sugestoes de melhoria"],
  "tone": "familiar|neutro|formal|negativo"
}

Critérios:
- Tom: deve ser positivo, familiar, inspiracional. Formal demais perde pontos (-10). Negativo = reprovado.
- Linguagem: PT-BR natural, sem gírias pesadas, sem palavrões.
- Hashtags: presença de pelo menos 1 de viagem/familia/turismo é desejável (+10).
- Clareza: frase curta, direto ao ponto = melhor (+5).
- CTA: ter chamada para ação (+5).

Retorne APENAS o JSON, sem markdown."""


class BrandGuard:
    def check(self, text: str, content_type: str = "caption") -> dict:
        if not text or not text.strip():
            return {
                "approved": False,
                "score": 0,
                "issues": ["Texto vazio"],
                "suggestions": ["Adicione conteudo ao texto"],
                "tone": "neutro",
                "brand_fit": 0, "clarity": 0, "hook_strength": 0, "humanness": 0,
                "platform_fit": 0, "novelty": 0, "conversion_intent": 0,
                "decision": "BLOCKED", "gates_failed": [],
            }

        # Cheques locais rápidos (antes do LLM)
        local_issues = []
        local_score = 70  # base

        text_lower = text.lower()
        for fw in FORBIDDEN_WORDS:
            if fw in text_lower:
                local_issues.append(f"Palavra proibida detectada: '{fw}'")
                local_score -= 30

        has_hashtag = any(ht in text_lower for ht in REQUIRED_HASHTAGS)
        if has_hashtag:
            local_score = min(local_score + 10, 100)

        # QualityGate 7 fatores (async → run sync via asyncio)
        quality_data = {}
        try:
            from intelligence.quality.quality_gate import QualityGate, QualityReport
            import asyncio
            gate = QualityGate()
            loop = asyncio.new_event_loop()
            report = loop.run_until_complete(gate.evaluate(text, content_type, "brand_guard"))
            loop.close()
            quality_data = {
                "brand_fit": report.brand_fit,
                "clarity": report.clarity,
                "hook_strength": report.hook_strength,
                "humanness": report.humanness,
                "platform_fit": report.platform_fit,
                "novelty": report.novelty,
                "conversion_intent": report.conversion_intent,
                "decision": report.decision,
                "gates_failed": [d.name for d in report.gates_failed],
                "composite_score": report.composite_score,
            }
            local_score = max(0, min(100, int((local_score + report.composite_score) / 2)))
        except Exception as qg_err:
            logger.warning(f"brand_guard QualityGate failed (non-fatal): {qg_err}")
            quality_data = {
                "brand_fit": local_score, "clarity": local_score, "hook_strength": local_score,
                "humanness": local_score, "platform_fit": local_score, "novelty": local_score,
                "conversion_intent": local_score, "decision": "APPROVED" if local_score >= 70 else "REFINE",
                "gates_failed": [], "composite_score": float(local_score),
            }

        # LLM check
        try:
            resp = completion(
                model="openai/local-fast",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Tipo: {content_type}\n\nTexto:\n{text[:1500]}"},
                ],
                max_tokens=300,
            )
            raw = resp.choices[0].message.content.strip()
            # Remove markdown se vier
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            result = json.loads(raw)
            # Mescla com checagens locais e quality gate
            result["issues"] = (result.get("issues") or []) + local_issues
            result["score"] = max(0, min(100, int((result.get("score", 70) + local_score) / 2)))
            result["approved"] = result["score"] >= 50 and not any(
                fw in text_lower for fw in FORBIDDEN_WORDS
            )
            result.update(quality_data)
            return result
        except Exception as e:
            logger.warning(f"brand_guard LLM failed: {e}")
            return {
                "approved": local_score >= 50,
                "score": local_score,
                "issues": local_issues or ["Verificacao LLM indisponivel"],
                "suggestions": ["Revise manualmente o conteudo"],
                "tone": "neutro",
                **quality_data,
            }
