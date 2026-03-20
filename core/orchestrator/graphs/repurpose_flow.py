"""
Publisher OS — Grafo LangGraph: Reaproveitamento Multi-Plataforma
Fluxo para adaptar conteúdo existente para múltiplas plataformas.
"""

from typing import TypedDict, Optional, List, Dict
from langgraph.graph import StateGraph, END


class RepurposeFlowState(TypedDict):
    original_content: str
    content_type: str  # "video", "blog", "post"
    platforms: List[str]
    analysis: Optional[dict]
    variants: Optional[Dict[str, dict]]
    assets: Optional[Dict[str, List[str]]]
    status: str


def analyze_content_node(state: RepurposeFlowState) -> RepurposeFlowState:
    """Nó 1: Analisa o conteúdo original."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    analysis = writer.analyze_content(state["original_content"], state["content_type"])
    return {**state, "analysis": analysis, "status": "analyzed"}


def generate_variants_node(state: RepurposeFlowState) -> RepurposeFlowState:
    """Nó 2: Gera variantes para cada plataforma."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    variants = {}
    for platform in state["platforms"]:
        variants[platform] = writer.adapt_for_platform(
            content=state["original_content"],
            analysis=state["analysis"],
            platform=platform
        )
    return {**state, "variants": variants, "status": "variants_generated"}


def generate_assets_node(state: RepurposeFlowState) -> RepurposeFlowState:
    """Nó 3: Gera assets visuais para cada variante."""
    from skills.image.carousel import CarouselCreator
    creator = CarouselCreator()
    assets = {}
    for platform, variant in state["variants"].items():
        if platform in ["instagram", "threads", "linkedin"]:
            assets[platform] = creator.create_platform_asset(variant, platform)
    return {**state, "assets": assets, "status": "completed"}


def build_graph() -> StateGraph:
    """Constrói e compila o grafo LangGraph."""
    graph = StateGraph(RepurposeFlowState)
    graph.add_node("analyze_content", analyze_content_node)
    graph.add_node("generate_variants", generate_variants_node)
    graph.add_node("generate_assets", generate_assets_node)

    graph.set_entry_point("analyze_content")
    graph.add_edge("analyze_content", "generate_variants")
    graph.add_edge("generate_variants", "generate_assets")
    graph.add_edge("generate_assets", END)

    return graph.compile()
