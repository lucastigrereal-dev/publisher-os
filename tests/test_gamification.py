"""Tests for gamification XP system."""
import pytest
from intelligence.gamification.xp_system import XP_MAP, LEVEL_THRESHOLDS, BADGES


def test_xp_content_produced():
    assert "content_produced" in XP_MAP
    assert XP_MAP["content_produced"] > 0


def test_xp_crew_completed():
    assert "crew_completed" in XP_MAP
    assert XP_MAP["crew_completed"] > 0


def test_xp_war_mode():
    assert "war_mode_activated" in XP_MAP
    assert XP_MAP["war_mode_activated"] > 0


def test_xp_content_published_highest():
    assert XP_MAP["content_published"] >= XP_MAP["content_produced"]


def test_levels_ordered_ascending():
    thresholds = [t[0] for t in LEVEL_THRESHOLDS]
    assert thresholds == sorted(thresholds)


def test_levels_start_at_zero():
    assert LEVEL_THRESHOLDS[0][0] == 0


def test_levels_have_names():
    for threshold, name in LEVEL_THRESHOLDS:
        assert isinstance(name, str)
        assert len(name) > 0


def test_minimum_levels():
    assert len(LEVEL_THRESHOLDS) >= 5


def test_badges_have_required_fields():
    for badge_id, badge in BADGES.items():
        assert "name" in badge, f"Badge '{badge_id}' missing 'name'"
        assert "emoji" in badge, f"Badge '{badge_id}' missing 'emoji'"


def test_badges_not_empty():
    assert len(BADGES) > 0


def test_first_crew_badge_exists():
    assert "first_crew" in BADGES


def test_streak_badges_exist():
    assert "streak_3" in BADGES
    assert "streak_7" in BADGES


def test_xp_map_all_positive():
    for action, xp in XP_MAP.items():
        assert xp > 0, f"XP for '{action}' should be positive"
