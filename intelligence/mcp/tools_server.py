"""
JARVIS MCP Server — expõe 18 tools como MCP tools.
Qualquer cliente MCP (Claude Desktop, Cursor, VS Code) pode usar.
Protocolo: stdio (default) ou SSE.
"""
import asyncio
import json
import logging
import sys
import os

sys.path.insert(0, "/app")
logger = logging.getLogger("jarvis_mcp")

# MCP imports
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    logger.warning("MCP SDK not available")

if MCP_AVAILABLE:
    server = Server("jarvis-publisher-os")

    TOOLS = [
        Tool(name="hook_generator", description="Gera hooks virais para Instagram em pt-BR. Use para iniciar qualquer peça de conteúdo.",
             inputSchema={"type": "object", "properties": {"topic": {"type": "string", "description": "Tema do conteúdo"}, "platform": {"type": "string", "default": "instagram"}, "tone": {"type": "string", "default": "emocional", "enum": ["emocional", "curiosidade", "contrarian"]}}, "required": ["topic"]}),

        Tool(name="caption_writer", description="Escreve legenda completa para post com emojis, hashtags e CTA.",
             inputSchema={"type": "object", "properties": {"topic": {"type": "string"}, "platform": {"type": "string", "default": "instagram"}, "hook": {"type": "string", "default": ""}}, "required": ["topic"]}),

        Tool(name="script_writer", description="Escreve roteiro para vídeo/reel com timing por cena.",
             inputSchema={"type": "object", "properties": {"topic": {"type": "string"}, "duration_seconds": {"type": "integer", "default": 30}, "style": {"type": "string", "default": "narrado"}}, "required": ["topic"]}),

        Tool(name="brand_check", description="Verifica se conteúdo respeita guidelines da marca. Retorna score 0-100.",
             inputSchema={"type": "object", "properties": {"content": {"type": "string"}, "page": {"type": "string", "default": "afamiliatigrereal"}}, "required": ["content"]}),

        Tool(name="seo_optimizer", description="Otimiza texto para SEO: hashtags, meta, keywords.",
             inputSchema={"type": "object", "properties": {"text": {"type": "string"}, "platform": {"type": "string", "default": "instagram"}, "topic": {"type": "string", "default": ""}}, "required": ["text"]}),

        Tool(name="trends_discovery", description="Descobre tendências do Google Trends para nicho viagem/família Brasil.",
             inputSchema={"type": "object", "properties": {"keywords": {"type": "string", "description": "Palavras separadas por vírgula"}, "days": {"type": "integer", "default": 7}}, "required": ["keywords"]}),

        Tool(name="trend_alert", description="Verifica se um tema específico está em tendência agora.",
             inputSchema={"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]}),

        Tool(name="creative_brief", description="Cria briefing criativo com conceito visual, tom e 3 variações.",
             inputSchema={"type": "object", "properties": {"topic": {"type": "string"}, "audience": {"type": "string", "default": "famílias"}, "platform": {"type": "string", "default": "instagram"}}, "required": ["topic"]}),

        Tool(name="humanizer", description="Reescreve texto removendo padrões de IA, tornando mais humano.",
             inputSchema={"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]}),

        Tool(name="caption_optimizer", description="Otimiza legenda existente para maior engajamento.",
             inputSchema={"type": "object", "properties": {"caption": {"type": "string"}, "platform": {"type": "string", "default": "instagram"}}, "required": ["caption"]}),

        Tool(name="comment_responder", description="Gera resposta para comentário no tom da marca Família Tigre.",
             inputSchema={"type": "object", "properties": {"comment": {"type": "string"}, "post_context": {"type": "string", "default": ""}}, "required": ["comment"]}),

        Tool(name="smart_schedule", description="Agenda conteúdo no melhor horário baseado em histórico.",
             inputSchema={"type": "object", "properties": {"content_type": {"type": "string"}, "page": {"type": "string"}, "preferred_date": {"type": "string", "default": ""}}, "required": ["content_type", "page"]}),

        Tool(name="ceo_briefing", description="Gera resumo proativo diário para o CEO com status e recomendações.",
             inputSchema={"type": "object", "properties": {}}),

        Tool(name="project_status", description="Verifica status de todos os jobs, skills e calendário.",
             inputSchema={"type": "object", "properties": {}}),

        Tool(name="ad_boost_recommend", description="Analisa posts e recomenda quais impulsionar.",
             inputSchema={"type": "object", "properties": {}}),

        Tool(name="content_judge", description="Avalia conteúdo com 5 dimensões. Retorna score e aprovação.",
             inputSchema={"type": "object", "properties": {"content": {"type": "string"}, "page_id": {"type": "string", "default": "afamiliatigrereal"}, "format_type": {"type": "string", "default": "carrossel"}}, "required": ["content"]}),

        Tool(name="memory_context", description="Busca contexto histórico (top hooks, padrões virais, temas saturados).",
             inputSchema={"type": "object", "properties": {"page_id": {"type": "string", "default": "afamiliatigrereal"}, "topic": {"type": "string", "default": ""}, "format_type": {"type": "string", "default": "carrossel"}}, "required": []}),

        Tool(name="run_crew", description="Dispara crew completa de produção (5 agentes). Demora ~15min.",
             inputSchema={"type": "object", "properties": {"topic": {"type": "string"}, "page": {"type": "string", "default": "afamiliatigrereal"}, "format_type": {"type": "string", "default": "carrossel"}}, "required": ["topic"]}),
    ]

    TOOL_MAP = {
        "hook_generator": lambda args: _call_tool("intelligence.tools.all_tools", "generate_hook", args.get("topic"), args.get("platform", "instagram"), args.get("tone", "emocional")),
        "caption_writer": lambda args: _call_tool("intelligence.tools.all_tools", "write_caption", args.get("topic"), args.get("platform", "instagram"), args.get("hook", "")),
        "script_writer": lambda args: _call_tool("intelligence.tools.all_tools", "write_script", args.get("topic"), args.get("duration_seconds", 30), args.get("style", "narrado")),
        "brand_check": lambda args: _call_tool("intelligence.tools.all_tools", "check_brand_guidelines", args.get("content"), args.get("page", "afamiliatigrereal")),
        "seo_optimizer": lambda args: _call_tool("intelligence.tools.all_tools", "optimize_seo", args.get("text"), args.get("platform", "instagram"), args.get("topic", "")),
        "trends_discovery": lambda args: _call_tool("intelligence.tools.all_tools", "discover_trends", args.get("keywords"), args.get("days", 7)),
        "trend_alert": lambda args: _call_tool("intelligence.tools.all_tools", "check_trend_alert", args.get("topic")),
        "creative_brief": lambda args: _call_tool("intelligence.tools.all_tools", "create_creative_brief", args.get("topic"), args.get("audience", "famílias"), args.get("platform", "instagram")),
        "humanizer": lambda args: _call_tool("intelligence.tools.all_tools", "humanize_text", args.get("text")),
        "caption_optimizer": lambda args: _call_tool("intelligence.tools.all_tools", "optimize_caption", args.get("caption"), args.get("platform", "instagram")),
        "comment_responder": lambda args: _call_tool("intelligence.tools.all_tools", "generate_reply", args.get("comment"), args.get("post_context", "")),
        "smart_schedule": lambda args: _call_tool("intelligence.tools.all_tools", "schedule_content", args.get("content_type"), args.get("page"), args.get("preferred_date", "")),
        "ceo_briefing": lambda args: _call_tool("intelligence.tools.all_tools", "generate_ceo_briefing"),
        "project_status": lambda args: _call_tool("intelligence.tools.all_tools", "check_project_status"),
        "ad_boost_recommend": lambda args: _call_tool("intelligence.tools.all_tools", "recommend_ad_boost"),
        "content_judge": lambda args: _call_judge(args),
        "memory_context": lambda args: _call_memory(args),
        "run_crew": lambda args: _call_crew(args),
    }

    def _call_tool(module_path, func_name, *args):
        try:
            import importlib
            mod = importlib.import_module(module_path)
            func = getattr(mod, func_name)
            result = func.run(*args) if hasattr(func, 'run') else func(*args)
            return json.dumps(result, ensure_ascii=False, default=str) if not isinstance(result, str) else result
        except Exception as e:
            return json.dumps({"error": str(e)})

    def _call_judge(args):
        try:
            from intelligence.evaluation.content_judge import ContentJudge
            judge = ContentJudge()
            v = judge.evaluate(args.get("content", ""), args.get("page_id", "afamiliatigrereal"), args.get("format_type", "carrossel"))
            return json.dumps(v.model_dump(), ensure_ascii=False)
        except Exception as e:
            return json.dumps({"error": str(e)})

    def _call_memory(args):
        try:
            from intelligence.memory.memory_service import get_context_for_production
            ctx = get_context_for_production(args.get("page_id", "afamiliatigrereal"), args.get("topic", ""), args.get("format_type", "carrossel"))
            return json.dumps(ctx, ensure_ascii=False, default=str)
        except Exception as e:
            return json.dumps({"error": str(e)})

    def _call_crew(args):
        try:
            import httpx
            resp = httpx.post("http://localhost:8000/api/v1/crews/run", json={
                "crew_type": "content_production", "topic": args.get("topic", ""),
                "page": args.get("page", "afamiliatigrereal"), "format_type": args.get("format_type", "carrossel")
            }, timeout=10)
            return resp.text
        except Exception as e:
            return json.dumps({"error": str(e)})

    @server.list_tools()
    async def handle_list_tools():
        return TOOLS

    @server.call_tool()
    async def handle_call_tool(name: str, arguments: dict):
        handler = TOOL_MAP.get(name)
        if not handler:
            return [TextContent(type="text", text=json.dumps({"error": f"Tool '{name}' not found"}))]
        result = handler(arguments)
        return [TextContent(type="text", text=result)]

    async def main():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream)

if __name__ == "__main__":
    if MCP_AVAILABLE:
        asyncio.run(main())
    else:
        print("MCP SDK not installed. Run: pip install mcp")
