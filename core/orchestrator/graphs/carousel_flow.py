"""
Publisher OS — Grafo LangGraph: Tema → Carrossel Instagram
Fluxo para transformar um tema em carrossel visual pronto para publicação.
"""

from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END


class CarouselFlowState(TypedDict):
    topic: str
    trending_keywords: Optional[List[str]]
    slides_content: Optional[List[dict]]
    slide_images: Optional[List[str]]
    caption: Optional[str]
    hashtags: Optional[List[str]]
    status: str


def research_trends_node(state: CarouselFlowState) -> CarouselFlowState:
    """Nó 1: Pesquisa tendências relacionadas ao tema."""
    from skills.trends.discovery import TrendsDiscovery
    trends = TrendsDiscovery()
    keywords = trends.get_trending_topics(state["topic"])
    return {**state, "trending_keywords": keywords, "status": "trends_found"}


def generate_content_node(state: CarouselFlowState) -> CarouselFlowState:
    """Nó 2: Gera conteúdo estruturado para os slides via LLM."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    slides = writer.generate_carousel_content(
        topic=state["topic"],
        keywords=state.get("trending_keywords", [])
    )
    return {**state, "slides_content": slides, "status": "content_generated"}


def render_slides_node(state: CarouselFlowState) -> CarouselFlowState:
    """Nó 3: Renderiza os slides como imagens PNG."""
    from skills.image.carousel import CarouselCreator
    creator = CarouselCreator()
    images = creator.create_carousel(state["slides_content"])
    return {**state, "slide_images": images, "status": "slides_rendered"}


def generate_caption_node(state: CarouselFlowState) -> CarouselFlowState:
    """Nó 4: Gera legenda e hashtags para o post."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    caption_data = writer.generate_caption(
        topic=state["topic"],
        slides=state["slides_content"]
    )
    return {
        **state,
        "caption": caption_data.get("caption"),
        "hashtags": caption_data.get("hashtags"),
        "status": "completed"
    }


def build_graph() -> StateGraph:
    """Constrói e compila o grafo LangGraph."""
    graph = StateGraph(CarouselFlowState)
    graph.add_node("research_trends", research_trends_node)
    graph.add_node("generate_content", generate_content_node)
    graph.add_node("render_slides", render_slides_node)
    graph.add_node("generate_caption", generate_caption_node)

    graph.set_entry_point("research_trends")
    graph.add_edge("research_trends", "generate_content")
    graph.add_edge("generate_content", "render_slides")
    graph.add_edge("render_slides", "generate_caption")
    graph.add_edge("generate_caption", END)

    return graph.compile()
