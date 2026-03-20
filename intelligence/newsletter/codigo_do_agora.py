"""
Newsletter Pipeline 6 — "Código do Agora"
Tema → pesquisa → artigo → HTML email → salva no Supabase.
Monetização por newsletter. Tabelas já existem no banco.
"""
import json
import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger("newsletter")


async def generate_newsletter(
    topic: str,
    edition_number: int = 1,
    target_length: int = 800,
) -> dict:
    """Gera edição completa da newsletter."""
    try:
        from intelligence.config import MEDIUM_LLM

        prompt = f"""Você é o editor da newsletter "Código do Agora" — uma newsletter semanal sobre viagem, família e lifestyle no Brasil.

EDIÇÃO #{edition_number}
TEMA: {topic}
TAMANHO: ~{target_length} palavras

Escreva a newsletter completa no formato JSON:
{{
  "title": "título chamativo",
  "subtitle": "subtítulo em 1 frase",
  "intro": "parágrafo de abertura pessoal (2-3 frases)",
  "sections": [
    {{"heading": "...", "body": "..."}},
    {{"heading": "...", "body": "..."}}
  ],
  "cta": "chamada para ação final",
  "ps": "PS: mensagem pessoal curta"
}}

Tom: pessoal, como se escrevesse pra um amigo. Sem linguagem de IA."""

        response = MEDIUM_LLM.call([{"role": "user", "content": prompt}])
        text = response if isinstance(response, str) else str(response)

        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            data = json.loads(text[start:end])
        else:
            data = {"title": topic, "subtitle": "", "intro": text[:300], "sections": [], "cta": "", "ps": ""}

        # Gera HTML
        html = _render_html(data, edition_number)

        # Salva no Supabase
        newsletter_id = await _save_to_db(data, html, edition_number, topic)

        return {
            "status": "ok",
            "newsletter_id": newsletter_id,
            "title": data.get("title", ""),
            "sections": len(data.get("sections", [])),
            "html_length": len(html),
            "edition": edition_number,
        }
    except Exception as e:
        logger.error(f"Newsletter generation failed: {e}")
        return {"status": "error", "error": str(e)}


def _render_html(data: dict, edition: int) -> str:
    """Renderiza newsletter como HTML email."""
    sections_html = ""
    for s in data.get("sections", []):
        sections_html += f"<h2 style='color:#1a1a1a;font-size:20px;margin-top:24px;'>{s.get('heading', '')}</h2>\n"
        sections_html += f"<p style='color:#333;font-size:16px;line-height:1.6;'>{s.get('body', '')}</p>\n"

    subtitle_block = f"<p style='color:#888;font-size:15px;font-style:italic;'>{data.get('subtitle', '')}</p>" if data.get('subtitle') else ""
    ps_block = f"<p style='color:#888;font-size:14px;margin-top:16px;font-style:italic;'>{data.get('ps', '')}</p>" if data.get('ps') else ""

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;max-width:600px;margin:0 auto;padding:20px;background:#f5f5f5;">
<div style="background:#fff;border-radius:12px;padding:32px;box-shadow:0 1px 3px rgba(0,0,0,0.1);">
  <div style="text-align:center;margin-bottom:24px;">
    <h1 style="color:#1a1a1a;font-size:28px;margin:0;">{data.get('title', '')}</h1>
    <p style="color:#666;font-size:14px;margin:4px 0;">Código do Agora · Edição #{edition}</p>
    {subtitle_block}
  </div>
  <p style="color:#333;font-size:16px;line-height:1.6;">{data.get('intro', '')}</p>
  {sections_html}
  <div style="background:#f0f7ff;border-radius:8px;padding:16px;margin-top:24px;">
    <p style="color:#1a5276;font-size:16px;font-weight:600;margin:0;">{data.get('cta', '')}</p>
  </div>
  {ps_block}
  <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
  <p style="color:#aaa;font-size:12px;text-align:center;">Código do Agora · Família Tigre · {datetime.now().year}</p>
</div>
</body></html>"""


async def _save_to_db(data: dict, html: str, edition: int, topic: str) -> str:
    """Salva newsletter no Supabase."""
    try:
        import psycopg2
        import uuid
        conn = psycopg2.connect(host="supabase-db", port=5432, user="postgres", password="r3UQy0fpwfIUXYLOFNTT3mD", dbname="postgres")
        cur = conn.cursor()
        nid = str(uuid.uuid4())
        cur.execute("""
            INSERT INTO newsletters (id, title, content_html, edition_number, topic, status, created_at)
            VALUES (%s, %s, %s, %s, %s, 'draft', NOW())
            ON CONFLICT DO NOTHING
        """, (nid, data.get("title", topic), html, edition, topic))
        conn.commit()
        conn.close()
        return nid
    except Exception as e:
        logger.warning(f"DB save failed: {e}")
        return f"local-{edition}"
