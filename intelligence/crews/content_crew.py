"""
Crew principal: produção de conteúdo completa.
Fluxo: estratégia → copy → revisão → publicação
"""
from crewai import Task, Crew, Process
from intelligence.config import MANAGER_LLM, EMBEDDER_CONFIG
from intelligence.agents.definitions import (
    creative_director, copywriter, brand_guard, seo_specialist, scheduler_agent
)
from intelligence.schemas.crew_schemas import StrategyOutput, CopyOutput, QualityOutput, SEOOutput, ScheduleOutput
import logging

logger = logging.getLogger("content_crew")


def create_content_crew(topic: str, page: str = "afamiliatigrereal",
                        format_type: str = "carrossel") -> Crew:
    """Cria e retorna a crew de produção de conteúdo."""

    # HISTORICAL RAG — busca contexto antes de criar tasks
    historical_context_str = ""
    try:
        from intelligence.memory.memory_service import get_context_for_production
        ctx = get_context_for_production(page, topic, format_type)
        top_hooks = ctx.get("top_hooks", [])
        viral = ctx.get("viral_patterns", [])
        saturated = ctx.get("saturated_topics", [])
        historical_context_str = (
            f"\n\n        CONTEXTO HISTÓRICO (use para orientar a estratégia):\n"
            f"        - Top hooks que performaram bem: {top_hooks}\n"
            f"        - Padrões virais identificados: {viral}\n"
            f"        - Temas saturados (EVITAR repetir): {saturated}"
        )
    except Exception as rag_err:
        logger.warning(f"Historical RAG failed (non-fatal): {rag_err}")

    task_strategy = Task(
        description=f"""Analise as tendências atuais e crie um briefing criativo para:
        - Tema: {topic}
        - Página: {page}
        - Formato: {format_type}

        Entregue:
        1. Conceito visual e tom
        2. 3 variações de abordagem (emocional, curiosidade, contrarian)
        3. Referências de conteúdo similar que performou bem
        4. Justificativa baseada em dados/trends{historical_context_str}""",
        expected_output="Briefing criativo completo com 3 variações de abordagem",
        agent=creative_director,
        output_pydantic=StrategyOutput
    )

    task_copy = Task(
        description=f"""Com base no briefing do Diretor Criativo, crie:
        1. Hook principal + 2 variações
        2. Copy completo para {format_type} (todos os slides se carrossel)
        3. Legenda para Instagram com emojis e CTA
        4. Adapte o tom para a voz da página {page}

        Regras:
        - Hook deve parar o scroll em 2 segundos
        - CTA específico (não genérico)
        - Texto humanizado (sem cara de IA)""",
        expected_output="Copy completo pronto para revisão do Brand Guard",
        agent=copywriter,
        context=[task_strategy],
        output_pydantic=CopyOutput
    )

    task_review = Task(
        description=f"""Revise TODO o conteúdo recebido do Copywriter:
        1. Verifique alinhamento com guidelines da página {page}
        2. Avalie potencial de engajamento (score 0-100)
        3. Se score < 70: REJEITE e explique O QUE refazer
        4. Se score >= 70: APROVE com sugestões opcionais
        5. Verifique se NÃO tem cara de IA

        Seja RIGOROSO. Melhor rejeitar do que publicar conteúdo medíocre.""",
        expected_output="Conteúdo APROVADO (score >= 70) ou FEEDBACK detalhado para reescrita",
        agent=brand_guard,
        context=[task_copy],
        output_pydantic=QualityOutput
    )

    task_seo = Task(
        description=f"""Para o conteúdo aprovado pelo Brand Guard:
        1. Otimize hashtags (5-10, mix popular + nicho)
        2. Otimize legenda para descoberta orgânica
        3. Adicione emojis estratégicos se faltarem
        4. Gere versão para TikTok e Threads se aplicável""",
        expected_output="Conteúdo otimizado para SEO com hashtags e versões multi-plataforma",
        agent=seo_specialist,
        context=[task_review],
        output_pydantic=SEOOutput
    )

    task_schedule = Task(
        description=f"""Agende o conteúdo finalizado:
        1. Determine o melhor horário para a página {page}
        2. Verifique se não conflita com outros posts agendados
        3. Confirme o slot no calendário editorial
        4. Retorne confirmação com data/hora agendada""",
        expected_output="Confirmação de agendamento com data, hora e slot no calendário",
        agent=scheduler_agent,
        context=[task_seo],
        output_pydantic=ScheduleOutput
    )

    crew = Crew(
        agents=[creative_director, copywriter, brand_guard, seo_specialist, scheduler_agent],
        tasks=[task_strategy, task_copy, task_review, task_seo, task_schedule],
        process=Process.hierarchical,
        manager_llm=MANAGER_LLM,
        verbose=True,
        memory=True,
        embedder=EMBEDDER_CONFIG,
        max_rpm=30,
        planning=False
    )

    return crew


def run_content_production(topic: str, page: str = "afamiliatigrereal",
                           format_type: str = "carrossel") -> dict:
    """Executa a crew completa de produção de conteúdo."""
    import datetime
    logger.info(f"Iniciando produção: {topic} para {page} ({format_type})")

    crew = create_content_crew(topic, page, format_type)
    result = crew.kickoff(inputs={
        "topic": topic,
        "page": page,
        "format": format_type,
        "date": datetime.date.today().isoformat()
    })

    logger.info(f"Produção concluída: {topic}")
    return {
        "status": "completed",
        "topic": topic,
        "page": page,
        "format": format_type,
        "result": str(result),
        "token_usage": getattr(result, "token_usage", None)
    }
