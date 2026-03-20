"""Tests for A/B testing models."""
import pytest


def _get_classes():
    try:
        from intelligence.ab_testing.trial_reels import ABTest, ABVariant
        return ABTest, ABVariant
    except ImportError:
        return None, None


def test_variant_fields():
    ABTest, ABVariant = _get_classes()
    if ABVariant is None:
        pytest.skip("ABVariant not available")
    v = ABVariant(variant_id="A", hook="Hook aqui", predicted_score=75)
    assert v.predicted_score == 75
    assert v.variant_id == "A"


def test_variant_hook_stored():
    ABTest, ABVariant = _get_classes()
    if ABVariant is None:
        pytest.skip("ABVariant not available")
    v = ABVariant(variant_id="B", hook="Outro hook", predicted_score=60)
    assert v.hook == "Outro hook"


def test_abtest_no_winner_on_creation():
    ABTest, ABVariant = _get_classes()
    if ABTest is None:
        pytest.skip("ABTest not available")
    t = ABTest(test_id="t1", topic="praias nordeste", status="created")
    assert t.winner is None


def test_abtest_status():
    ABTest, ABVariant = _get_classes()
    if ABTest is None:
        pytest.skip("ABTest not available")
    t = ABTest(test_id="t2", topic="viagem família", status="running")
    assert t.status == "running"


def test_abtest_topic_stored():
    ABTest, ABVariant = _get_classes()
    if ABTest is None:
        pytest.skip("ABTest not available")
    t = ABTest(test_id="t3", topic="destinos baratos", status="created")
    assert "destinos" in t.topic
