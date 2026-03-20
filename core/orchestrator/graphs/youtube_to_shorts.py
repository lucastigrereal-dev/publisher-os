"""
Publisher OS — Grafo LangGraph: YouTube → N Shorts
Fluxo stateful para transformar vídeos longos em clipes verticais.
"""

from typing import TypedDict, Optional, List
from langgraph.graph import StateGraph, END


class YouTubeToShortsState(TypedDict):
    url: str
    num_shorts: int
    video_path: Optional[str]
    transcription: Optional[dict]
    moments: Optional[List[dict]]
    shorts: Optional[List[str]]
    status: str


def download_node(state: YouTubeToShortsState) -> YouTubeToShortsState:
    """Nó 1: Baixa o vídeo do YouTube."""
    from skills.download.downloader import Downloader
    downloader = Downloader()
    result = downloader.download_video(state["url"])
    return {**state, "video_path": result.get("file_path"), "status": "downloaded"}


def transcribe_node(state: YouTubeToShortsState) -> YouTubeToShortsState:
    """Nó 2: Transcreve o áudio com timestamps."""
    from skills.transcribe.transcriber import Transcriber
    transcriber = Transcriber()
    result = transcriber.transcribe(state["video_path"])
    return {**state, "transcription": result, "status": "transcribed"}


def find_moments_node(state: YouTubeToShortsState) -> YouTubeToShortsState:
    """Nó 3: Identifica os melhores momentos via LLM."""
    from skills.content.script_writer import ScriptWriter
    writer = ScriptWriter()
    moments = writer.find_interesting_moments(
        transcription=state["transcription"],
        num_moments=state["num_shorts"]
    )
    return {**state, "moments": moments, "status": "moments_found"}


def create_shorts_node(state: YouTubeToShortsState) -> YouTubeToShortsState:
    """Nó 4: Cria os clipes verticais com legendas."""
    from skills.video.short_creator import ShortCreator
    creator = ShortCreator()
    shorts = creator.create_shorts(
        video_path=state["video_path"],
        moments=state["moments"]
    )
    return {**state, "shorts": shorts, "status": "completed"}


def build_graph() -> StateGraph:
    """Constrói e compila o grafo LangGraph."""
    graph = StateGraph(YouTubeToShortsState)
    graph.add_node("download", download_node)
    graph.add_node("transcribe", transcribe_node)
    graph.add_node("find_moments", find_moments_node)
    graph.add_node("create_shorts", create_shorts_node)

    graph.set_entry_point("download")
    graph.add_edge("download", "transcribe")
    graph.add_edge("transcribe", "find_moments")
    graph.add_edge("find_moments", "create_shorts")
    graph.add_edge("create_shorts", END)

    return graph.compile()


if __name__ == "__main__":
    app = build_graph()
    result = app.invoke({
        "url": "https://www.youtube.com/watch?v=EXAMPLE",
        "num_shorts": 3,
        "video_path": None,
        "transcription": None,
        "moments": None,
        "shorts": None,
        "status": "pending"
    })
    print(f"Status final: {result['status']}")
    print(f"Shorts gerados: {result.get('shorts')}")
