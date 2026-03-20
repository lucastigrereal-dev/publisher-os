"""Tests for war mode module structure."""
import pytest


def test_war_mode_importable():
    from intelligence.modes.war_mode import activate_war_mode, check_war_status, PAGES
    assert activate_war_mode is not None
    assert check_war_status is not None


def test_pages_list():
    from intelligence.modes.war_mode import PAGES
    assert len(PAGES) == 6
    assert "afamiliatigrereal" in PAGES
    assert "lucastigrereal" in PAGES


def test_format_map():
    from intelligence.modes.war_mode import FORMAT_MAP
    assert "afamiliatigrereal" in FORMAT_MAP
    valid_formats = {"carrossel", "reel", "multi_copy"}
    for page, fmt in FORMAT_MAP.items():
        assert fmt in valid_formats


def test_xp_import_in_war_mode():
    """Verify war_mode.py imports gamification correctly."""
    import intelligence.modes.war_mode as wm
    import inspect
    src = inspect.getsource(wm)
    assert "award_xp" in src
    assert "war_mode_activated" in src
