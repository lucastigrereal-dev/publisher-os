"""
Publisher OS — Grafo LangGraph: Produção Completa
Fluxo end-to-end: pesquisa → roteiro → vídeo → publicação.
"""

from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END


class FullProductionState(TypedDict):
    mission: str
    topic: str
    platforms: List[str]
    research: Optional[dict]
    scripts: Optional[List[dict]]
    media: Optional[List[str]]
    captions: Optional[List[dict]]
    published: Optional[List[dict]]
    status: str


def research_node(state: FullProductionState) -> FullProductionState:
    from core.orchestrator.agents.researcher import ResearcherAgent
    researcher = ResearcherAgent()
    research = researcher.research(state["topic"])
    return {**state, "research": research, "status": "researched"}


def write_node(state: FullProductionState) -> FullProductionState:
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    scripts = writer.write_full_production_scripts(state["topic"], state["research"])
    return {**state, "scripts": scripts, "status": "written"}


def produce_node(state: FullProductionState) -> FullProductionState:
    from skills.video.composer import Composer
    composer = Composer()
    media = [composer.produce(script) for script in state["scripts"]]
    return {**state, "media": media, "status": "produced"}


def caption_node(state: FullProductionState) -> FullProductionState:
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    captions = [
        writer.generate_multiplatform_caption(script, state["topic"])
        for script in state["scripts"]
    ]
    return {**state, "captions": captions, "status": "captioned"}


def publish_node(state: FullProductionState) -> FullProductionState:
    published = [
        {"platform": p, "status": "queued"}
        for p in state["platforms"]
    ]
    return {**state, "published": published, "status": "completed"}


def build_graph() -> StateGraph:
    graph = StateGraph(FullProductionState)
    graph.add_node("research", research_node)
    graph.add_node("write", write_node)
    graph.add_node("produce", produce_node)
    graph.add_node("caption", caption_node)
    graph.add_node("publish", publish_node)

    graph.set_entry_point("research")
    graph.add_edge("research", "write")
    graph.add_edge("write", "produce")
    graph.add_edge("produce", "caption")
    graph.add_edge("caption", "publish")
    graph.add_edge("publish", END)

    return graph.compile()
