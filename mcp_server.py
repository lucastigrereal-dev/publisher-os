"""
Publisher OS MCP Server — JARVIS Interface
Expõe as capabilities do Publisher OS como tools MCP para Claude Code / Open WebUI.

Uso:
    python mcp_server.py                  # stdio (para Claude Code)
    python mcp_server.py --sse 8765       # SSE HTTP server

Adicionar ao Claude Code:
    claude mcp add publisher-os -- python3 ~/publisher-os/mcp_server.py
"""
import sys
import json
import asyncio
import argparse
import httpx
from typing import Optional

BASE_URL = "http://localhost:8000"
HTTP_TIMEOUT = 60.0


async def _get(path: str, params: dict = None) -> dict:
    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
        r = await client.get(f"{BASE_URL}{path}", params=params or {})
        r.raise_for_status()
        return r.json()


async def _post(path: str, body: dict = None) -> dict:
    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
        r = await client.post(f"{BASE_URL}{path}", json=body or {})
        r.raise_for_status()
        return r.json()


# ─────────────────────────────────────────────
#  MCP Server definition (mcp >= 1.0 FastMCP)
# ─────────────────────────────────────────────
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "Publisher OS",
    instructions=(
        "JARVIS — sistema de produção de conteúdo para 6 páginas do Instagram (690K seguidores). "
        "Use produce_content para criar jobs de produção, check_job para acompanhar, "
        "get_briefing para o status do dia, e run_crew para acionar a inteligência completa."
    ),
)


# ═══════════════════════════════════════════
# TOOLS — Produção de Conteúdo
# ═══════════════════════════════════════════

@mcp.tool()
async def produce_content(
    tema: str,
    pagina: str = "afamiliatigrereal",
    formato: str = "carrossel",
) -> str:
    """
    Cria um job de produção de conteúdo via CrewAI Flow.

    Args:
        tema: Tema do conteúdo (ex: "viagem em família para Natal")
        pagina: Handle da página Instagram (afamiliatigrereal, lucastigrereal, etc.)
        formato: Tipo de conteúdo — carrossel | reel | multi_copy
    """
    data = await _post("/api/v2/content/produce", {
        "tema": tema,
        "pagina": pagina,
        "formato": formato,
    })
    job_id = data.get("job_id", "?")
    return (
        f"✅ Job criado: `{job_id}` (tipo: flow_v2)\n"
        f"Tema: {tema} | Página: {pagina} | Formato: {formato}\n"
        f"Use check_job('{job_id}') para acompanhar."
    )


@mcp.tool()
async def run_crew(
    topic: str,
    formato: str = "carrossel",
    pagina: str = "afamiliatigrereal",
) -> str:
    """
    Aciona a crew completa de inteligência (20 agentes, produção profunda).
    Mais lento (~15min) mas com estratégia, SEO, brand guard e agendamento.

    Args:
        topic: Tema do conteúdo
        formato: carrossel | reel | multi_copy
        pagina: Handle da página Instagram
    """
    data = await _post("/api/v1/crews/run", {
        "topic": topic,
        "formato": formato,
        "pagina": pagina,
    })
    job_id = data.get("job_id", "?")
    return (
        f"🧠 Crew iniciada: job `{job_id}`\n"
        f"5 crews, 20 agentes, estratégia+copy+qualidade+publicação+intel\n"
        f"Tempo estimado: 10-20 min. Use check_job('{job_id}') para acompanhar."
    )


@mcp.tool()
async def quick_command(command: str) -> str:
    """
    Executa um comando em linguagem natural no Publisher OS.
    Ex: 'cria 5 shorts do video https://youtube.com/...'
        'faz um carrossel sobre viagem em família'
        'reposta o melhor conteúdo de hoje'

    Args:
        command: Comando em português natural
    """
    data = await _post("/api/command", {"command": command})
    jobs = data.get("jobs", [data])
    result = []
    for job in jobs:
        job_id = job.get("job_id", job.get("id", "?"))
        tipo = job.get("type", "?")
        result.append(f"• Job `{job_id}` ({tipo})")
    return f"✅ {len(jobs)} job(s) criado(s):\n" + "\n".join(result)


# ═══════════════════════════════════════════
# TOOLS — Monitoramento de Jobs
# ═══════════════════════════════════════════

@mcp.tool()
async def check_job(job_id: str) -> str:
    """
    Verifica o status e resultado de um job de produção.

    Args:
        job_id: ID do job (curto, ex: '8e15f0ad' ou UUID completo)
    """
    # Tenta Flow v2 primeiro
    try:
        data = await _get(f"/api/v2/content/{job_id}/status")
        if data and "error" not in data:
            status = data.get("status", "?")
            result_raw = data.get("result", "")
            lines = [f"**Job** `{job_id}` — Status: `{status}`"]
            if result_raw:
                try:
                    result = json.loads(result_raw) if isinstance(result_raw, str) else result_raw
                    lines.append(f"Copy (preview): {str(result.get('copy', ''))[:200]}")
                    lines.append(f"Brand score: {result.get('brand_score', '?')}")
                    lines.append(f"Agendado: {result.get('scheduled', '?')}")
                except Exception:
                    lines.append(f"Resultado: {str(result_raw)[:300]}")
            error = data.get("error", "")
            if error:
                lines.append(f"⚠️ Erro: {error}")
            return "\n".join(lines)
    except Exception:
        pass

    # Fallback: jobs API principal
    try:
        jobs = await _get("/api/jobs")
        job_list = jobs if isinstance(jobs, list) else jobs.get("jobs", [])
        for job in job_list:
            if str(job.get("id", "")).startswith(job_id) or job.get("job_id", "") == job_id:
                status = job.get("status", "?")
                return (
                    f"**Job** `{job_id}` — Status: `{status}`\n"
                    f"Tipo: {job.get('type', '?')} | Criado: {job.get('created_at', '?')}\n"
                    f"Output: {str(job.get('output_path', job.get('result', '')))[:200]}"
                )
        return f"Job `{job_id}` não encontrado."
    except Exception as e:
        return f"Erro ao buscar job: {e}"


@mcp.tool()
async def list_jobs(limit: int = 10, status: str = "") -> str:
    """
    Lista jobs recentes com status.

    Args:
        limit: Quantos jobs retornar (padrão: 10)
        status: Filtrar por status (done, running, failed, needs_review) — vazio = todos
    """
    params = {"limit": limit}
    if status:
        params["status"] = status
    data = await _get("/api/jobs", params)
    jobs = data if isinstance(data, list) else data.get("jobs", [])

    if not jobs:
        return "Nenhum job encontrado."

    lines = [f"**{len(jobs)} job(s):**"]
    for job in jobs[:limit]:
        j_id = str(job.get("id", job.get("job_id", "?")))[:8]
        j_status = job.get("status", "?")
        j_type = job.get("type", "?")
        j_time = str(job.get("created_at", ""))[:16]
        icon = {"done": "✅", "running": "🔄", "failed": "❌", "needs_review": "⚠️"}.get(j_status, "⬜")
        lines.append(f"{icon} `{j_id}` {j_type} ({j_status}) {j_time}")
    return "\n".join(lines)


# ═══════════════════════════════════════════
# TOOLS — Inteligência & Contexto
# ═══════════════════════════════════════════

@mcp.tool()
async def get_briefing() -> str:
    """
    Retorna o briefing diário do CEO: stats das 24h, fila de produção,
    recomendações do JARVIS e status dos sistemas.
    """
    data = await _get("/api/briefing")
    briefing_text = data.get("briefing", data.get("text", ""))
    stats = data.get("stats", {})

    lines = ["## Briefing JARVIS"]
    if stats:
        lines.append(f"Jobs hoje: {stats.get('jobs_today', 0)} | Na fila: {stats.get('queued', 0)} | Concluídos: {stats.get('done', 0)}")
    if briefing_text:
        lines.append("")
        lines.append(briefing_text[:1000])
    return "\n".join(lines) if lines else str(data)[:500]


@mcp.tool()
async def get_trends(nicho: str = "família viagem") -> str:
    """
    Detecta tendências em alta no nicho para orientar a produção do dia.

    Args:
        nicho: Nicho de busca (ex: "família viagem", "hotel turismo", etc.)
    """
    data = await _get("/api/trends")
    trends = data if isinstance(data, list) else data.get("trends", [data])

    lines = ["## Tendências em Alta"]
    for t in trends[:5]:
        if isinstance(t, dict):
            keyword = t.get("keyword", t.get("term", "?"))
            spike = t.get("spike_ratio", t.get("score", "?"))
            brief = t.get("brief", "")[:120]
            lines.append(f"• **{keyword}** (spike: {spike}x) — {brief}")
        else:
            lines.append(f"• {t}")
    return "\n".join(lines)


@mcp.tool()
async def get_calendar(days: int = 7) -> str:
    """
    Retorna o calendário editorial dos próximos dias.

    Args:
        days: Quantos dias à frente mostrar (padrão: 7)
    """
    data = await _get("/api/calendar")
    posts = data if isinstance(data, list) else data.get("calendar", data.get("posts", []))

    if not posts:
        return "Calendário vazio. Use produce_content para adicionar conteúdo."

    lines = [f"## Calendário Editorial ({len(posts)} posts)"]
    for post in posts[:days * 3]:
        if isinstance(post, dict):
            date = post.get("date", post.get("scheduled_date", "?"))
            page = post.get("page", post.get("pagina", "?"))
            tipo = post.get("type", post.get("formato", "?"))
            title = post.get("title", post.get("tema", ""))[:60]
            status = post.get("status", "draft")
            icon = {"published": "✅", "scheduled": "📅", "draft": "📝", "cancelled": "❌"}.get(status, "⬜")
            lines.append(f"{icon} {date} | @{page} | {tipo} — {title}")
    return "\n".join(lines)


@mcp.tool()
async def get_memory_context(
    pagina: str = "afamiliatigrereal",
    topic: str = "",
    formato: str = "carrossel",
) -> str:
    """
    Busca contexto histórico de alta performance para uma página/tema.
    Retorna: top hooks que engajaram, temas saturados, padrões virais.

    Args:
        pagina: Handle da página Instagram
        topic: Tema que vai ser produzido
        formato: Tipo de conteúdo (carrossel, reel, multi_copy)
    """
    data = await _get("/api/v1/memory/context", {
        "page_id": pagina,
        "topic": topic,
        "format_type": formato,
    })

    lines = [f"## Contexto Histórico — @{pagina}"]

    top_hooks = data.get("top_hooks", [])
    if top_hooks:
        lines.append("\n**Top Hooks (alta performance):**")
        for h in top_hooks[:3]:
            if isinstance(h, dict):
                hook_text = h.get("hook", "")[:100]
                eng = h.get("engagement_rate", 0)
                lines.append(f"• {hook_text} (eng: {eng:.1%})")
            else:
                lines.append(f"• {h}")

    saturated = data.get("saturated_topics", [])
    if saturated:
        lines.append(f"\n**Temas saturados (evitar):** {', '.join(str(s) for s in saturated[:3])}")

    viral_patterns = data.get("viral_patterns", [])
    if viral_patterns:
        lines.append("\n**Padrões virais:**")
        for p in viral_patterns[:2]:
            lines.append(f"• {str(p)[:100]}")

    return "\n".join(lines) if len(lines) > 1 else "Memória vazia para esta página. Produza conteúdo para acumular contexto."


@mcp.tool()
async def evaluate_content(
    content: str,
    pagina: str = "afamiliatigrereal",
    formato: str = "carrossel",
) -> str:
    """
    Avalia a qualidade de um conteúdo antes de publicar.
    Retorna score composto + breakdown: brand_fit, clarity, hook_strength, SEO, etc.

    Args:
        content: Texto do conteúdo (hook + legenda)
        pagina: Página onde vai publicar
        formato: Tipo (carrossel, reel, multi_copy)
    """
    data = await _post("/api/v1/judge/evaluate", {
        "content": content,
        "page_id": pagina,
        "format_type": formato,
    })

    verdict = data.get("verdict", data)
    score = verdict.get("composite_score", verdict.get("score", "?"))
    approved = verdict.get("approved", False)
    feedback = verdict.get("feedback", "")[:200]

    icon = "✅" if approved else "⚠️"
    lines = [
        f"{icon} **Score: {score}/100** ({'aprovado' if approved else 'revisar'})",
        f"Brand fit: {verdict.get('brand_fit', '?')} | Clareza: {verdict.get('clarity', '?')} | Hook: {verdict.get('hook_strength', '?')}",
    ]
    if feedback:
        lines.append(f"\nFeedback: {feedback}")
    issues = verdict.get("issues", [])
    if issues:
        lines.append(f"Issues: {', '.join(issues[:3])}")
    return "\n".join(lines)


# ═══════════════════════════════════════════
# TOOLS — Sistema & Skills
# ═══════════════════════════════════════════

@mcp.tool()
async def get_system_status() -> str:
    """
    Status geral do Publisher OS: saúde dos serviços, modelo ativo,
    fila de jobs e custo do dia.
    """
    try:
        health = await _get("/health")
    except Exception:
        health = {"status": "offline"}

    lines = [f"## Publisher OS Status — {health.get('status', '?').upper()}"]

    try:
        models = await _get("/api/models")
        active = models.get("active_mode", "?")
        lines.append(f"Modo: `{active}` | {len(models.get('models', []))} modelos disponíveis")
    except Exception:
        pass

    try:
        jobs_data = await _get("/api/jobs", {"limit": 5})
        jobs = jobs_data if isinstance(jobs_data, list) else jobs_data.get("jobs", [])
        running = sum(1 for j in jobs if j.get("status") == "running")
        done_today = sum(1 for j in jobs if j.get("status") == "done")
        lines.append(f"Jobs rodando: {running} | Concluídos (recentes): {done_today}")
    except Exception:
        pass

    try:
        costs = await _get("/api/costs")
        total = costs.get("total_today_usd", costs.get("total", 0))
        lines.append(f"Custo hoje: US${total:.4f}")
    except Exception:
        pass

    return "\n".join(lines)


@mcp.tool()
async def list_skills(tier: str = "") -> str:
    """
    Lista as skills disponíveis no Publisher OS.

    Args:
        tier: Filtrar por tier — core | strategy | analytics | meta (vazio = todos)
    """
    try:
        data = await _get("/api/skills")
        skills = data if isinstance(data, list) else data.get("skills", [])
    except Exception:
        # Fallback: lê o registry local
        import yaml
        try:
            with open("/app/skills-registry.yaml") as f:
                registry = yaml.safe_load(f)
            skills = registry.get("skills", [])
        except Exception:
            return "Não foi possível listar as skills."

    if tier:
        skills = [s for s in skills if s.get("tier", "") == tier]

    lines = [f"## Skills ({len(skills)} total)"]
    tiers = {}
    for s in skills:
        t = s.get("tier", "outros")
        tiers.setdefault(t, []).append(s)

    for t, skill_list in sorted(tiers.items()):
        lines.append(f"\n**{t.upper()}** ({len(skill_list)})")
        for s in skill_list[:10]:
            name = s.get("name", "?")
            lifecycle = s.get("lifecycle", "?")
            icon = {"production": "✅", "beta": "🟡", "experimental": "🔵"}.get(lifecycle, "⬜")
            lines.append(f"  {icon} {name}")

    return "\n".join(lines)


# ═══════════════════════════════════════════
# RESOURCES
# ═══════════════════════════════════════════

@mcp.resource("jarvis://status")
async def resource_status() -> str:
    """Status atual do JARVIS em tempo real."""
    return await get_system_status()


@mcp.resource("jarvis://calendar")
async def resource_calendar() -> str:
    """Calendário editorial da semana."""
    return await get_calendar(7)


@mcp.resource("jarvis://pages")
async def resource_pages() -> str:
    """6 páginas Instagram gerenciadas pelo Publisher OS."""
    try:
        data = await _get("/api/pages")
        pages = data if isinstance(data, list) else data.get("pages", [])
        lines = ["## Páginas Instagram"]
        for p in pages:
            name = p.get("page_name", p.get("username", "?"))
            followers = p.get("followers", 0)
            niche = p.get("niche", "?")
            lines.append(f"• @{name} — {followers:,} seguidores | {niche}")
        return "\n".join(lines)
    except Exception as e:
        return f"Erro: {e}"


# ═══════════════════════════════════════════
# Entry point
# ═══════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Publisher OS MCP Server")
    parser.add_argument("--sse", type=int, default=None, metavar="PORT",
                        help="Run as SSE HTTP server on PORT instead of stdio")
    parser.add_argument("--base-url", default=BASE_URL,
                        help=f"Publisher OS API base URL (default: {BASE_URL})")
    args = parser.parse_args()

    BASE_URL = args.base_url  # type: ignore[assignment]

    if args.sse:
        import uvicorn
        from mcp.server.sse import SseServerTransport
        transport = SseServerTransport("/messages/")
        sse_app = mcp.get_asgi_app(transport)
        print(f"Publisher OS MCP Server (SSE) on http://localhost:{args.sse}", file=sys.stderr)
        uvicorn.run(sse_app, host="0.0.0.0", port=args.sse)
    else:
        print("Publisher OS MCP Server (stdio) starting...", file=sys.stderr)
        mcp.run()
