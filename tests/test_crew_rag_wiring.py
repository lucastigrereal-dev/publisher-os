"""Tests verifying Historical RAG is wired into content_crew.py."""
import pytest
import inspect


def test_content_crew_imports_memory():
    from intelligence.crews import content_crew
    src = inspect.getsource(content_crew)
    assert "get_context_for_production" in src


def test_content_crew_has_historical_context():
    from intelligence.crews import content_crew
    src = inspect.getsource(content_crew)
    assert "historical_context" in src or "CONTEXTO HISTÓRICO" in src


def test_content_crew_has_top_hooks():
    from intelligence.crews import content_crew
    src = inspect.getsource(content_crew)
    assert "top_hooks" in src


def test_content_crew_has_saturated_topics():
    from intelligence.crews import content_crew
    src = inspect.getsource(content_crew)
    assert "saturated_topics" in src or "EVITAR" in src


def test_content_crew_rag_in_task_description():
    from intelligence.crews import content_crew
    src = inspect.getsource(content_crew)
    # RAG context goes into the task description
    assert "task_strategy" in src
    assert "historical_context_str" in src
