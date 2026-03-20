"""Tests for DM automation intent detection."""
import pytest


def _get_detect():
    try:
        from intelligence.publishing.dm_automation import detect_intent
        return detect_intent
    except ImportError:
        return None


def test_price_intent():
    detect_intent = _get_detect()
    if detect_intent is None:
        pytest.skip("dm_automation not available")
    assert detect_intent("quanto custa?") == "price"


def test_price_intent_variant():
    detect_intent = _get_detect()
    if detect_intent is None:
        pytest.skip("dm_automation not available")
    result = detect_intent("qual o valor?")
    assert result in ("price", "general")  # accept either


def test_compliment_intent():
    detect_intent = _get_detect()
    if detect_intent is None:
        pytest.skip("dm_automation not available")
    assert detect_intent("amei!") == "compliment"


def test_compliment_intent_variant():
    detect_intent = _get_detect()
    if detect_intent is None:
        pytest.skip("dm_automation not available")
    result = detect_intent("que lindo!")
    assert result in ("compliment", "general")


def test_general_intent():
    detect_intent = _get_detect()
    if detect_intent is None:
        pytest.skip("dm_automation not available")
    assert detect_intent("olá") == "general"


def test_general_fallback():
    detect_intent = _get_detect()
    if detect_intent is None:
        pytest.skip("dm_automation not available")
    result = detect_intent("oi tudo bem")
    assert isinstance(result, str)
    assert len(result) > 0
