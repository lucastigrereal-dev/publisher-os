"""Tests for memory service categories and structure."""
import pytest
from intelligence.memory.memory_service import CATEGORIES


def test_categories_exists():
    assert isinstance(CATEGORIES, dict)


def test_hooks_category():
    assert "hooks" in CATEGORIES


def test_viral_patterns_category():
    assert "viral_patterns" in CATEGORIES


def test_minimum_categories():
    assert len(CATEGORIES) >= 5


def test_all_values_are_strings():
    for k, v in CATEGORIES.items():
        assert isinstance(v, str), f"Category '{k}' value should be a string"


def test_performance_category():
    assert "performance" in CATEGORIES


def test_golden_hours_category():
    assert "golden_hours" in CATEGORIES


def test_saturated_topics_category():
    assert "saturated_topics" in CATEGORIES
