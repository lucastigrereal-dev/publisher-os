#!/usr/bin/env python3
"""
Publisher OS — CrewAI Orchestrator Skill (Camada 3: Orquestração)
Motor para construir e gerenciar equipes de agentes de IA utilizando o framework CrewAI.
"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Any

# Importar CrewAI
try:
    from crewai import Agent, Task, Crew, Process
except ImportError:
    logging.error("❌ CrewAI não instalado. Instale-o com: pip install crewai")
    raise RuntimeError("CrewAI não instalado.")

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-crewai-orchestrator")

class CrewAIOrchestrator:
    """Classe para construir e gerenciar equipes de agentes com CrewAI."""
    
    def __init__(self):
        logger.info("✅ CrewAIOrchestrator inicializado.")

    def create_agent(self, role: str, goal: str, backstory: str, tools: List[Any] = None, verbose: bool = True, allow_delegation: bool = False) -> Agent:
        """Cria um agente CrewAI com as configurações especificadas."""
        return Agent(
            role=role,
            goal=goal,
            backstory=backstory,
            tools=tools if tools else [],
            verbose=verbose,
            allow_delegation=allow_delegation
        )

    def create_task(self, description: str, agent: Agent, expected_output: str = None) -> Task:
        """Cria uma tarefa CrewAI para um agente específico."""
        return Task(
            description=description,
            agent=agent,
            expected_output=expected_output
        )

    def run_crew(self, agents: List[Agent], tasks: List[Task], process: Process = Process.sequential, verbose: int = 2) -> Dict[str, Any]:
        """Executa uma equipe (Crew) de agentes para completar uma série de tarefas."""
        logger.info("🚀 Iniciando execução da CrewAI...")
        
        crew = Crew(
            agents=agents,
            tasks=tasks,
            process=process,
            verbose=verbose
        )
        
        try:
            result = crew.kickoff()
            logger.info("✅ Execução da CrewAI concluída com sucesso.")
            return {"status": "success", "output": result}
        except Exception as e:
            logger.error(f"❌ Erro na execução da CrewAI: {e}")
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Exemplo de uso
    import json
    
    orchestrator = CrewAIOrchestrator()

    # 1. Definir Agentes
    researcher = orchestrator.create_agent(
        role='Pesquisador de Tendências',
        goal='Identificar tópicos virais no nicho de tecnologia',
        backstory='Um especialista em SEO e tendências de redes sociais com 10 anos de experiência.',
        allow_delegation=False
    )

    writer = orchestrator.create_agent(
        role='Roteirista Criativo',
        goal='Escrever roteiros envolventes para vídeos curtos com alto potencial viral',
        backstory='Um roteirista premiado com foco em storytelling para mídias sociais.',
        allow_delegation=True
    )

    # 2. Definir Tarefas
    research_task = orchestrator.create_task(
        description='Pesquisar os 5 tópicos mais quentes sobre IA para o TikTok esta semana. Inclua dados de engajamento e palavras-chave relevantes.',
        agent=researcher,
        expected_output='Um relatório detalhado com os 5 tópicos, métricas e palavras-chave em formato Markdown.'
    )

    write_script_task = orchestrator.create_task(
        description='Com base nos tópicos pesquisados, criar um roteiro de 60 segundos para um TikTok sobre o tópico mais promissor. O roteiro deve incluir um hook forte, desenvolvimento do tema e um CTA claro.',
        agent=writer,
        expected_output='Um roteiro de vídeo curto em formato de texto, pronto para produção.'
    )

    # 3. Executar a Missão da Equipe
    mission_result = orchestrator.run_crew(
        agents=[researcher, writer],
        tasks=[research_task, write_script_task],
        process=Process.sequential
    )

    if mission_result["status"] == "success":
        print("\n--- Missão da Equipe Concluída ---")
        print(mission_result["output"])
    else:
        print(f"❌ Erro na missão: {mission_result['message']}")
