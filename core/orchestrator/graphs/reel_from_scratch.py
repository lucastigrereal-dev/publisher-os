"""
Publisher OS — Grafo LangGraph: Tema → Reels Originais (do zero)
Fluxo para criar reels verticais originais a partir de um tema.
"""

from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END


class ReelFromScratchState(TypedDict):
    topic: str
    num_reels: int
    scripts: Optional[List[dict]]
    audio_paths: Optional[List[str]]
    footage_paths: Optional[List[str]]
    composed_videos: Optional[List[str]]
    final_reels: Optional[List[str]]
    captions: Optional[List[dict]]
    status: str


def research_node(state: ReelFromScratchState) -> ReelFromScratchState:
    """Nó 1: Pesquisa ângulos e referências sobre o tema."""
    from core.orchestrator.agents.researcher import ResearcherAgent
    researcher = ResearcherAgent()
    research = researcher.research(state["topic"])
    return {**state, "status": "researched", "_research": research}


def write_scripts_node(state: ReelFromScratchState) -> ReelFromScratchState:
    """Nó 2: Gera roteiros de 30-60s para cada reel."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    scripts = [
        writer.write_reel_script(state["topic"], index=i)
        for i in range(state["num_reels"])
    ]
    return {**state, "scripts": scripts, "status": "scripts_written"}


def generate_audio_node(state: ReelFromScratchState) -> ReelFromScratchState:
    """Nó 3A: Gera voiceover via Kokoro TTS."""
    from skills.tts.narrator import Narrator
    narrator = Narrator()
    audio_paths = [
        narrator.narrate(script['text'], output_name=f"reel_{i}_audio")
        for i, script in enumerate(state["scripts"])
    ]
    return {**state, "audio_paths": audio_paths, "status": "audio_generated"}


def find_footage_node(state: ReelFromScratchState) -> ReelFromScratchState:
    """Nó 3B: Busca vídeos de fundo (B-roll) para cada reel."""
    from skills.footage.browser_automator import FootageFinder
    finder = FootageFinder()
    footage_paths = [
        finder.find_footage(script["visual_prompts"])
        for script in state["scripts"]
    ]
    return {**state, "footage_paths": footage_paths, "status": "footage_found"}


def compose_reels_node(state: ReelFromScratchState) -> ReelFromScratchState:
    """Nó 4: Compõe os reels com voz + footage + legendas."""
    from skills.video.composer import Composer
    from skills.video.subtitler import Subtitler
    composer = Composer()
    subtitler = Subtitler()
    final_reels = []
    for i, (audio, footage, script) in enumerate(
        zip(state["audio_paths"], state["footage_paths"], state["scripts"])
    ):
        composed = composer.compose(audio_path=audio, footage_path=footage, output_name=f"reel_{i}")
        subtitled = subtitler.burn_subtitles(composed, script['text'], output_name=f"reel_{i}_final")
        final_reels.append(subtitled)
    return {**state, "final_reels": final_reels, "status": "reels_composed"}


def generate_captions_node(state: ReelFromScratchState) -> ReelFromScratchState:
    """Nó 5: Gera legendas multi-plataforma para cada reel."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    captions = [
        writer.generate_multiplatform_caption(script, state["topic"])
        for script in state["scripts"]
    ]
    return {**state, "captions": captions, "status": "completed"}


def build_graph() -> StateGraph:
    """Constrói e compila o grafo LangGraph."""
    graph = StateGraph(ReelFromScratchState)
    graph.add_node("research", research_node)
    graph.add_node("write_scripts", write_scripts_node)
    graph.add_node("generate_audio", generate_audio_node)
    graph.add_node("find_footage", find_footage_node)
    graph.add_node("compose_reels", compose_reels_node)
    graph.add_node("generate_captions", generate_captions_node)

    graph.set_entry_point("research")
    graph.add_edge("research", "write_scripts")
    graph.add_edge("write_scripts", "generate_audio")
    graph.add_edge("write_scripts", "find_footage")
    graph.add_edge("generate_audio", "compose_reels")
    graph.add_edge("find_footage", "compose_reels")
    graph.add_edge("compose_reels", "generate_captions")
    graph.add_edge("generate_captions", END)

    return graph.compile()
