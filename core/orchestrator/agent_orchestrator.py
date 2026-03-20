#!/usr/bin/env python3
"""
Publisher OS — LangGraph Orchestrator Skill (Camada 3: Orquestração)
Motor para construir e gerenciar agentes estatais de longa duração utilizando o framework LangGraph.
"""

import os
import logging
from pathlib import Path
from typing import TypedDict, List, Annotated

# Importar LangGraph
try:
    from langgraph.graph import StateGraph, END, START
    from langgraph.graph.message import add_messages
except ImportError:
    logging.error("❌ LangGraph não instalado. Instale-o com: pip install langgraph")
    raise RuntimeError("LangGraph não instalado.")

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-langgraph-orchestrator")

class AgentState(TypedDict):
    """Representa o estado do agente no grafo."""
    messages: Annotated[List[str], add_messages]
    video_url: str
    transcription: str
    shorts_generated: List[str]
    status: str

class LangGraphOrchestrator:
    """Classe para construir e gerenciar workflows de agentes com LangGraph."""
    
    def __init__(self):
        logger.info("✅ LangGraphOrchestrator inicializado.")

    def create_simple_workflow(self, nodes: dict, edges: list, entry_point: str, state_class: TypedDict = AgentState):
        """Cria um workflow simples com base nos nós e arestas fornecidos.

        Args:
            nodes (dict): Um dicionário onde as chaves são nomes dos nós e os valores são as funções dos nós.
            edges (list): Uma lista de tuplas (origem, destino) para as arestas do grafo.
            entry_point (str): O nome do nó de entrada do grafo.
            state_class (TypedDict): A classe TypedDict que define o estado do grafo.

        Returns:
            CompiledGraph: O grafo compilado pronto para ser executado.
        """
        workflow = StateGraph(state_class)
        
        for node_name, node_func in nodes.items():
            workflow.add_node(node_name, node_func)
        
        for source, target in edges:
            workflow.add_edge(source, target)
            
        workflow.set_entry_point(entry_point)
        workflow.add_edge(list(nodes.keys())[-1], END) # Adiciona uma aresta do último nó para END por padrão

        logger.info("✅ Workflow LangGraph simples criado e compilado.")
        return workflow.compile()

    def run_workflow(self, compiled_graph, initial_state: dict):
        """Executa um workflow LangGraph compilado."

        Args:
            compiled_graph (CompiledGraph): O grafo compilado a ser executado.
            initial_state (dict): O estado inicial para a execução do grafo.

        Returns:
            dict: O estado final após a execução do grafo.
        """
        logger.info("🚀 Iniciando execução do workflow LangGraph...")
        final_state = None
        for state in compiled_graph.stream(initial_state):
            logger.debug(f"Estado intermediário: {state}")
            final_state = state
        logger.info("✅ Execução do workflow LangGraph concluída.")
        return final_state

if __name__ == "__main__":
    # Exemplo de uso
    def download_node(state: AgentState):
        print(f"Baixando vídeo: {state['video_url']}")
        # Simular chamada à skill de download
        state['transcription'] = "Transcrição simulada do vídeo..."
        state['messages'].append("Vídeo baixado e transcrito.")
        return state

    def transcribe_node(state: AgentState):
        print(f"Transcrevendo vídeo: {state['transcription'][:20]}...")
        # Simular chamada à skill de transcrição
        state['shorts_generated'] = ["short1.mp4", "short2.mp4"]
        state['messages'].append("Shorts gerados.")
        return state

    orchestrator = LangGraphOrchestrator()

    nodes = {
        "download": download_node,
        "transcribe": transcribe_node
    }
    edges = [
        ("download", "transcribe")
    ]
    entry_point = "download"

    # Criar um grafo com o estado personalizado
    class CustomState(TypedDict):
        video_url: str
        transcription: str
        shorts_generated: List[str]
        messages: Annotated[List[str], add_messages]
        status: str

    compiled_app = orchestrator.create_simple_workflow(nodes, edges, entry_point, state_class=CustomState)

    initial_state = {
        "video_url": "https://youtube.com/watch?v=example",
        "transcription": "",
        "shorts_generated": [],
        "messages": [],
        "status": "pending"
    }
    final_state = orchestrator.run_workflow(compiled_app, initial_state)

    print(f"\n--- Estado Final ---")
    print(json.dumps(final_state, indent=2, ensure_ascii=False))
