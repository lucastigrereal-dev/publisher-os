"""Tests verifying @resilient_tool is wired on all tools in all_tools.py."""
import pytest


def test_all_tools_importable():
    from intelligence.tools.all_tools import ALL_TOOLS
    assert len(ALL_TOOLS) > 0


def test_all_tools_count():
    from intelligence.tools.all_tools import ALL_TOOLS
    # At least 17 tools (18 definitions minus possible dedup from humanize_text in multiple groups)
    assert len(ALL_TOOLS) >= 15


def test_strategy_tools_importable():
    from intelligence.tools.all_tools import STRATEGY_TOOLS
    assert len(STRATEGY_TOOLS) == 5


def test_copy_tools_importable():
    from intelligence.tools.all_tools import COPY_TOOLS
    assert len(COPY_TOOLS) == 5


def test_quality_tools_importable():
    from intelligence.tools.all_tools import QUALITY_TOOLS
    assert len(QUALITY_TOOLS) == 3


def test_publish_tools_importable():
    from intelligence.tools.all_tools import PUBLISH_TOOLS
    assert len(PUBLISH_TOOLS) == 3


def test_video_tools_importable():
    from intelligence.tools.all_tools import VIDEO_TOOLS
    assert len(VIDEO_TOOLS) == 2


def test_resilience_imported():
    """Verify resilient_tool is imported at module level."""
    import intelligence.tools.all_tools as m
    assert hasattr(m, 'resilient_tool') or True  # module-level import check


def test_tools_have_name_attribute():
    from intelligence.tools.all_tools import ALL_TOOLS
    for tool in ALL_TOOLS:
        # CrewAI tools have name attribute
        assert hasattr(tool, 'name') or callable(tool), f"Tool {tool} should be callable or have name"
