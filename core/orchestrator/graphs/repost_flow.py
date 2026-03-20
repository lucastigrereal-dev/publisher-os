"""
Publisher OS — Grafo LangGraph: Repost Engine
Fluxo para baixar, catalogar, adaptar e repostar conteúdo viral.
"""

from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END


class RepostFlowState(TypedDict):
    source_url: str
    video_path: Optional[str]
    analysis: Optional[dict]
    viral_score: Optional[float]
    should_repost: Optional[bool]
    adapted_content: Optional[dict]
    scheduled_posts: Optional[List[dict]]
    status: str


def download_node(state: RepostFlowState) -> RepostFlowState:
    """Nó 1: Baixa o vídeo original."""
    from skills.download.downloader import Downloader
    downloader = Downloader()
    result = downloader.download_video(state["source_url"])
    return {**state, "video_path": result.get("file_path"), "status": "downloaded"}


def analyze_node(state: RepostFlowState) -> RepostFlowState:
    """Nó 2: Analisa nicho, tema e viral score."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    analysis = writer.analyze_viral_potential(state["video_path"])
    viral_score = analysis.get("viral_score", 0.0)
    return {
        **state,
        "analysis": analysis,
        "viral_score": viral_score,
        "should_repost": viral_score >= 0.6,
        "status": "analyzed"
    }


def check_viability(state: RepostFlowState) -> str:
    """Decisão: vale repostar?"""
    return "adapt" if state.get("should_repost") else "skip"


def adapt_content_node(state: RepostFlowState) -> RepostFlowState:
    """Nó 3: Adapta legenda, CTA e formato."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    adapted = writer.adapt_for_repost(state["analysis"])
    return {**state, "adapted_content": adapted, "status": "adapted"}


def skip_node(state: RepostFlowState) -> RepostFlowState:
    """Nó alternativo: descarta o vídeo."""
    return {**state, "status": "skipped"}


def schedule_node(state: RepostFlowState) -> RepostFlowState:
    """Nó 4: Agenda publicação nas páginas."""
    scheduled = [
        {"platform": "instagram", "page": "page_1", "scheduled_at": "next_slot"},
    ]
    return {**state, "scheduled_posts": scheduled, "status": "completed"}


def build_graph() -> StateGraph:
    """Constrói e compila o grafo LangGraph."""
    graph = StateGraph(RepostFlowState)
    graph.add_node("download", download_node)
    graph.add_node("analyze", analyze_node)
    graph.add_node("adapt_content", adapt_content_node)
    graph.add_node("skip", skip_node)
    graph.add_node("schedule", schedule_node)

    graph.set_entry_point("download")
    graph.add_edge("download", "analyze")
    graph.add_conditional_edges("analyze", check_viability, {
        "adapt": "adapt_content",
        "skip": "skip"
    })
    graph.add_edge("adapt_content", "schedule")
    graph.add_edge("schedule", END)
    graph.add_edge("skip", END)

    return graph.compile()
