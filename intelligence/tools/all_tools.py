"""
Wrappers das 21 skills existentes como @tool para CrewAI.
Cada skill existente vira uma ferramenta que agentes podem usar.
NÃO altera as skills originais — só cria wrappers.
"""
from crewai.tools import tool
from intelligence.tools.resilience import resilient_tool
import json
import os
import sys

# Adiciona /app ao path pra importar skills
sys.path.insert(0, "/app")

_api_fallback = lambda *a, **k: json.dumps({"error": "API indisponível", "fallback": True})

# ══════════════════════════════════════
# PESQUISA & INTELIGÊNCIA
# ══════════════════════════════════════

@tool("Trends Discovery")
@resilient_tool(fallback_fn=_api_fallback, max_attempts=3)
def discover_trends(keywords: str, days: int = 7) -> str:
    """Descobre tendências do Google Trends para palavras-chave no Brasil.
    Use quando precisar saber o que está em alta no nicho viagem/família.
    keywords: palavras separadas por vírgula (máximo 5).
    Retorna ranking de interesse e queries relacionadas."""
    try:
        from skills.strategy.trends_discovery import TrendsDiscovery
        result = TrendsDiscovery().discover(keywords=keywords, days=days)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em trends_discovery: {str(e)}"

@tool("Trend Alert")
@resilient_tool(fallback_fn=_api_fallback, max_attempts=3)
def check_trend_alert(topic: str) -> str:
    """Verifica se um tema específico está em tendência agora.
    Use antes de criar conteúdo para validar se o tema é relevante.
    Retorna: trending (bool), score, recomendação."""
    try:
        from skills.strategy.trend_alert import TrendAlert
        result = TrendAlert().check(topic=topic)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em trend_alert: {str(e)}"

# ══════════════════════════════════════
# TEXTO & COPY
# ══════════════════════════════════════

@tool("Hook Generator")
@resilient_tool(max_attempts=3)
def generate_hook(topic: str, platform: str = "instagram", tone: str = "emocional") -> str:
    """Gera hooks virais para redes sociais dado um tema.
    Use quando precisar de um gancho inicial que para o scroll.
    Retorna: hook principal + 3 variações."""
    try:
        from skills.content.hook_generator import HookGenerator
        # Real method: generate_hook(topic, hook_type) — NOT generate()
        result = HookGenerator().generate_hook(topic=topic, hook_type=tone)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em hook_generator: {str(e)}"

@tool("Caption Writer")
@resilient_tool(max_attempts=3)
def write_caption(topic: str, platform: str = "instagram", hook: str = "") -> str:
    """Escreve legenda completa para post de rede social.
    Use após ter o hook definido para criar a legenda com CTA.
    Retorna: legenda completa com emojis, hashtags e CTA."""
    try:
        from skills.content.caption_writer import CaptionWriter
        # Real method: write_caption(topic, platform) — NOT write()
        result = CaptionWriter().write_caption(topic=topic, platform=platform)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em caption_writer: {str(e)}"

@tool("Script Writer")
@resilient_tool(max_attempts=3)
def write_script(topic: str, duration_seconds: int = 30, style: str = "narrado") -> str:
    """Escreve roteiro para vídeo/reel com timing por cena.
    Use para criar roteiros de reels, shorts ou vídeos faceless.
    Retorna: roteiro com cenas, texto de narração e dicas visuais."""
    try:
        from skills.content.script_writer import ScriptWriter
        # Real method: generate_reel_script(transcription, tone) — NOT write()
        result = ScriptWriter().generate_reel_script(transcription=topic, tone=style)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em script_writer: {str(e)}"

@tool("Caption Optimizer")
@resilient_tool(max_attempts=3)
def optimize_caption(caption: str, platform: str = "instagram") -> str:
    """Otimiza uma legenda existente para maior engajamento.
    Use quando uma legenda precisa de melhoria sem reescrever do zero.
    Retorna: legenda otimizada + score de melhoria."""
    try:
        from skills.content.caption_optimizer import CaptionOptimizer
        result = CaptionOptimizer().optimize(caption=caption, platform=platform)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em caption_optimizer: {str(e)}"

@tool("Humanizer")
@resilient_tool(max_attempts=3)
def humanize_text(text: str) -> str:
    """Reescreve texto removendo padrões de IA e tornando mais humano.
    Use SEMPRE antes de publicar qualquer texto gerado por IA.
    Retorna: texto humanizado sem clichês de IA."""
    try:
        from skills.content.humanizer import Humanizer
        result = Humanizer().humanize(text=text)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em humanizer: {str(e)}"

@tool("SEO Optimizer")
@resilient_tool(max_attempts=3)
def optimize_seo(text: str, platform: str = "instagram", topic: str = "") -> str:
    """Otimiza texto para SEO da plataforma: hashtags, meta, keywords.
    Use para adicionar hashtags otimizadas e melhorar descoberta orgânica.
    Retorna: texto otimizado + hashtags + score SEO."""
    try:
        from skills.content.seo_optimizer import SeoOptimizer
        # Real method: optimize_batch(text, topic) — NOT optimize()
        result = SeoOptimizer().optimize_batch(text=text, topic=topic)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em seo_optimizer: {str(e)}"

@tool("Comment Responder")
@resilient_tool(max_attempts=3)
def generate_reply(comment: str, post_context: str = "") -> str:
    """Gera resposta para comentário no tom da marca Família Tigre.
    Use para responder comentários de seguidores mantendo a voz da página.
    Retorna: resposta + confidence score."""
    try:
        from skills.publishing.comment_responder import CommentResponder
        # Real method: reply_batch(comments: list, post_context) — NOT reply()
        result = CommentResponder().reply_batch(comments=[comment], post_context=post_context)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em comment_responder: {str(e)}"

# ══════════════════════════════════════
# ESTRATÉGIA & GESTÃO
# ══════════════════════════════════════

@tool("Creative Brief")
@resilient_tool(max_attempts=3)
def create_creative_brief(topic: str, campaign: str = "", audience: str = "famílias", platform: str = "instagram") -> str:
    """Cria briefing criativo completo com conceito visual, tom e variações.
    Use no INÍCIO de qualquer produção para definir a direção criativa.
    Retorna: conceito, mood, cores, tom, formato e 3 variações de abordagem."""
    try:
        from skills.strategy.creative_director import CreativeDirector
        # Real params: tema, campanha, publico, plataforma — NOT topic, campaign, audience, platform
        result = CreativeDirector().brief(tema=topic, campanha=campaign, publico=audience, plataforma=platform)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em creative_director: {str(e)}"

@tool("Project Status")
@resilient_tool(max_attempts=3)
def check_project_status() -> str:
    """Verifica status de todos os jobs, skills e calendário.
    Use para monitorar prazos, jobs atrasados e gaps no calendário.
    Retorna: jobs pendentes, falhados, skills degradadas, slots vazios."""
    try:
        from skills.strategy.project_manager import ProjectManager
        result = ProjectManager().check()
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em project_manager: {str(e)}"

@tool("CEO Briefing")
@resilient_tool(max_attempts=3)
def generate_ceo_briefing() -> str:
    """Gera resumo proativo diário para o CEO.
    Use para montar o briefing matinal com status, trends e recomendações.
    Retorna: saudação, stats, recomendações, ações prioritárias."""
    try:
        from skills.strategy.ceo_assistant import CeoAssistant
        result = CeoAssistant().briefing()
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em ceo_assistant: {str(e)}"

@tool("Brand Guard Check")
@resilient_tool(max_attempts=3)
def check_brand_guidelines(content: str, page: str = "afamiliatigrereal") -> str:
    """Verifica se conteúdo respeita guidelines da marca da página.
    Use ANTES de aprovar qualquer conteúdo para publicação.
    Retorna: approved (bool), score 0-100, issues, sugestões."""
    try:
        from skills.quality.brand_guard import BrandGuard
        result = BrandGuard().check(content, page)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em brand_guard: {str(e)}"

@tool("Smart Schedule")
@resilient_tool(max_attempts=3)
def schedule_content(content_type: str, page: str, preferred_date: str = "") -> str:
    """Agenda conteúdo no melhor horário baseado em histórico de engagement.
    Use para agendar posts no golden hour de cada página.
    Retorna: horário sugerido, justificativa, slot no calendário."""
    try:
        from skills.strategy.smart_scheduler import SmartScheduler
        # Real method: best_time(platform) — NOT schedule()
        result = SmartScheduler().best_time(platform="instagram")
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em smart_scheduler: {str(e)}"

@tool("Ad Boost Recommendation")
@resilient_tool(max_attempts=3)
def recommend_ad_boost() -> str:
    """Analisa posts recentes e recomenda quais impulsionar.
    Use para decidir onde investir budget de tráfego pago.
    Retorna: top posts pra impulsionar, budget sugerido, público."""
    try:
        from skills.publishing.ad_booster import AdBooster
        result = AdBooster().recommendations()
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em ad_booster: {str(e)}"

# ══════════════════════════════════════
# VÍDEO & ÁUDIO (chamam FFmpeg)
# ══════════════════════════════════════

@tool("Audio Enhance")
@resilient_tool(max_attempts=3)
def enhance_audio(file_path: str, mode: str = "full_enhance") -> str:
    """Melhora qualidade de áudio: normaliza volume, remove ruído, equaliza voz.
    Use DEPOIS do TTS para melhorar narração antes de montar o vídeo.
    mode: normalize, denoise, eq_voice, full_enhance.
    Retorna: path do áudio processado."""
    try:
        from skills.audio.audio_enhancer import AudioEnhancer
        result = AudioEnhancer().enhance(file_path=file_path, mode=mode)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em audio_enhancer: {str(e)}"

@tool("Motion Effects")
@resilient_tool(max_attempts=3)
def apply_motion_effect(file_path: str, effect: str = "ken_burns") -> str:
    """Aplica efeitos de movimento em vídeo ou imagem via FFmpeg.
    Use para dar vida a imagens estáticas ou melhorar vídeos.
    effect: zoom_in, ken_burns, fade_in, fade_out, speed_ramp.
    Retorna: path do vídeo com efeito."""
    try:
        from skills.video.motion_effects import MotionEffects
        result = MotionEffects().apply(file_path=file_path, effect=effect)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as e:
        return f"Erro em motion_effects: {str(e)}"


# ══════════════════════════════════════
# GRUPOS DE TOOLS POR CREW
# ══════════════════════════════════════

STRATEGY_TOOLS = [discover_trends, check_trend_alert, create_creative_brief, check_project_status, generate_ceo_briefing]
COPY_TOOLS = [generate_hook, write_caption, write_script, optimize_caption, humanize_text]
QUALITY_TOOLS = [check_brand_guidelines, optimize_seo, humanize_text]
PUBLISH_TOOLS = [schedule_content, recommend_ad_boost, generate_reply]
VIDEO_TOOLS = [enhance_audio, apply_motion_effect]
ALL_TOOLS = STRATEGY_TOOLS + COPY_TOOLS + QUALITY_TOOLS + PUBLISH_TOOLS + VIDEO_TOOLS
