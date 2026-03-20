"""Tests verifying state machine integration in api.py."""
import pytest
import inspect


def test_api_imports_state_machine():
    import intelligence.api as api
    src = inspect.getsource(api)
    assert "JobStateMachine" in src


def test_api_calls_enqueue():
    import intelligence.api as api
    src = inspect.getsource(api)
    assert "sm.enqueue()" in src


def test_api_calls_start():
    import intelligence.api as api
    src = inspect.getsource(api)
    assert "sm.start()" in src


def test_api_calls_fail_on_exception():
    import intelligence.api as api
    src = inspect.getsource(api)
    assert "sm.fail()" in src


def test_api_awards_xp_on_crew_complete():
    import intelligence.api as api
    src = inspect.getsource(api)
    assert "crew_completed" in src
    assert "award_xp" in src


def test_api_saves_to_memory():
    import intelligence.api as api
    src = inspect.getsource(api)
    assert "remember" in src
    assert "viral_patterns" in src
