import unittest
import json
from unittest.mock import patch, MagicMock
from typing import TypedDict, List, Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import END

from skills.langgraph_orchestrator.agent_orchestrator import LangGraphOrchestrator, AgentState

class TestLangGraphOrchestrator(unittest.TestCase):

    def setUp(self):
        self.orchestrator = LangGraphOrchestrator()

    def test_create_simple_workflow_success(self):
        def node1(state: AgentState):
            state["messages"].append("Node 1 executed")
            return state

        def node2(state: AgentState):
            state["messages"].append("Node 2 executed")
            return state

        nodes = {
            "node1": node1,
            "node2": node2
        }
        edges = [
            ("node1", "node2")
        ]
        entry_point = "node1"

        compiled_graph = self.orchestrator.create_simple_workflow(nodes, edges, entry_point)
        self.assertIsNotNone(compiled_graph)

    def test_run_workflow_success(self):
        def download_node(state: AgentState):
            state["video_url"] = "https://example.com/video.mp4"
            state["transcription"] = "Video transcription..."
            state["messages"].append("Video downloaded and transcribed.")
            return state

        def process_node(state: AgentState):
            state["shorts_generated"].append("short_clip_1.mp4")
            state["messages"].append("Shorts processed.")
            return state

        nodes = {
            "download": download_node,
            "process": process_node
        }
        edges = [
            ("download", "process")
        ]
        entry_point = "download"

        class CustomState(TypedDict):
            video_url: str
            transcription: str
            shorts_generated: List[str]
            messages: Annotated[List[str], add_messages]
            status: str

        compiled_graph = self.orchestrator.create_simple_workflow(nodes, edges, entry_point, state_class=CustomState)

        initial_state = {
            "video_url": "",
            "transcription": "",
            "shorts_generated": [],
            "messages": [],
            "status": "pending"
        }
        final_state = self.orchestrator.run_workflow(compiled_graph, initial_state)

        self.assertEqual(final_state["video_url"], "https://example.com/video.mp4")
        self.assertIn("Video downloaded and transcribed.", final_state["messages"])
        self.assertIn("Shorts processed.", final_state["messages"])
        self.assertIn("short_clip_1.mp4", final_state["shorts_generated"])

    def test_run_workflow_empty_nodes(self):
        with self.assertRaises(Exception):
            self.orchestrator.create_simple_workflow({}, [], "start")

if __name__ == "__main__":
    unittest.main()
