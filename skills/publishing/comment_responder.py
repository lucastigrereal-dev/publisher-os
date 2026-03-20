"""Publisher OS — Skill: comment_responder
Gera respostas para comentários no tom da marca Família Tigre.
"""
import os
import json
import logging
from typing import Dict, Any

from litellm import completion
from core.policy_engine import get_engine

logger = logging.getLogger(__name__)

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

BRAND_SYSTEM = """Você é o community manager oficial da Família Tigre, uma família brasileira que viaja pelo Brasil e produz conteúdo sobre turismo, hospedagem, gastronomia e experiências.

TOM DA MARCA:
- Simpático, caloroso e familiar (como responder um amigo)
- Usa emojis com moderação (1-3 por resposta)
- Sempre positivo e inclusivo
- Nunca polêmico, nunca político, nunca inadequado
- Usa "você" não "tu"
- PT-BR natural, sem formalidade excessiva

REGRAS:
- Pergunta sobre destino → responde com dica real e específica
- Elogio → agradece genuinamente + 1 CTA sutil (salva, segue, etc.)
- Crítica construtiva → agradece o feedback + convida pro DM
- Crítica agressiva → responde com elegância + ignora a agressividade
- Pergunta sobre preço/pacote → direciona pro DM ou link na bio
- Spam/irrelevante → não responde (retorna needs_review)

PROIBIDO:
- Nunca mencionar concorrentes
- Nunca dar informações falsas sobre destinos
- Nunca fazer promessas de recompensa
- Nunca responder sobre política ou religião"""


class CommentResponder:
    def __init__(self):
        self.engine = get_engine()

    def reply(
        self,
        comment_text: str,
        post_context: str = "",
        platform: str = "instagram",
        commenter_name: str = "",
    ) -> Dict[str, Any]:
        model = self.engine.choose_model("caption")

        name_part = f"O comentarista se chama @{commenter_name}. " if commenter_name else ""

        prompt = f"""Comentário recebido no {platform}:
"{comment_text}"

Contexto do post: "{post_context or 'post sobre viagem/turismo'}"
{name_part}

Gere a resposta em JSON:
{{
  "response": "resposta completa, natural, no tom da marca",
  "tone": "elogio | pergunta | crítica | spam | neutro",
  "confidence": 85,
  "needs_ceo_review": false,
  "reason": "por que esse tom/abordagem",
  "alternative_response": "versão alternativa mais curta ou mais longa"
}}

IMPORTANTE:
- Se o comentário for spam ou inadequado: needs_ceo_review=true, confidence=30
- Se você não tem certeza da resposta: confidence < 70, needs_ceo_review=true
- A resposta deve parecer humana e personalizada, não robótica"""

        try:
            response = completion(
                model=f"openai/{model}",
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": BRAND_SYSTEM},
                    {"role": "user", "content": prompt},
                ],
                response_format={"type": "json_object"},
                max_tokens=600,
            )
            data = json.loads(response.choices[0].message.content.strip())

            # Force review if confidence is low
            confidence = int(data.get("confidence", 100))
            if confidence < 60:
                data["needs_ceo_review"] = True

            return {
                "success": True,
                "comment": comment_text,
                "platform": platform,
                **data,
            }
        except Exception as e:
            logger.error(f"CommentResponder error: {e}")
            return {
                "success": False,
                "error": str(e)[:200],
                "comment": comment_text,
                "response": "",
                "tone": "neutro",
                "confidence": 0,
                "needs_ceo_review": True,
            }

    def reply_batch(self, comments: list, post_context: str = "") -> Dict[str, Any]:
        """Processa múltiplos comentários."""
        results = []
        for comment in comments:
            text = comment.get("text", "") if isinstance(comment, dict) else str(comment)
            name = comment.get("username", "") if isinstance(comment, dict) else ""
            r = self.reply(text, post_context, commenter_name=name)
            results.append(r)
        needs_review = [r for r in results if r.get("needs_ceo_review")]
        return {
            "success": True,
            "total": len(results),
            "needs_review_count": len(needs_review),
            "replies": results,
        }
