"""
Publisher OS — Grafo LangGraph: Tema → Copy Multi-Plataforma
Fluxo para gerar copy completo para todas as plataformas a partir de um tema.
"""

from typing import TypedDict, Optional, Dict, List
from langgraph.graph import StateGraph, END


class CopyFlowState(TypedDict):
    topic: str
    research: Optional[dict]
    base_script: Optional[str]
    copy_variants: Optional[Dict[str, str]]
    status: str


def research_node(state: CopyFlowState) -> CopyFlowState:
    from core.orchestrator.agents.researcher import ResearcherAgent
    researcher = ResearcherAgent()
    research = researcher.research(state["topic"])
    return {**state, "research": research, "status": "researched"}


def write_base_node(state: CopyFlowState) -> CopyFlowState:
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    base = writer.write_base_script(state["topic"], state["research"])
    return {**state, "base_script": base, "status": "base_written"}


def derive_copy_node(state: CopyFlowState) -> CopyFlowState:
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    variants = writer.derive_multiplatform_copy(state["base_script"], state["topic"])
    return {**state, "copy_variants": variants, "status": "completed"}


def build_graph() -> StateGraph:
    graph = StateGraph(CopyFlowState)
    graph.add_node("research", research_node)
    graph.add_node("write_base", write_base_node)
    graph.add_node("derive_copy", derive_copy_node)

    graph.set_entry_point("research")
    graph.add_edge("research", "write_base")
    graph.add_edge("write_base", "derive_copy")
    graph.add_edge("derive_copy", END)

    return graph.compile()
