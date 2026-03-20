import pytest
from core.policy_engine_v2 import select_model, get_model_recommendation, Difficulty


def test_trivial_uses_local():
    model = select_model(difficulty=Difficulty.TRIVIAL)
    # TRIVIAL only has local-fast in candidates → always local
    assert "ollama" in model or "qwen" in model


def test_force_local():
    model = select_model(force_local=True)
    assert "ollama" in model or "qwen" in model


def test_hard_returns_model_string():
    model = select_model(difficulty=Difficulty.HARD)
    assert isinstance(model, str)
    assert len(model) > 0


def test_skill_recommendation():
    rec = get_model_recommendation("hook_generator")
    assert rec["difficulty"] == "EASY"
    assert "model" in rec
    assert rec["skill"] == "hook_generator"


def test_creative_director_recommendation():
    rec = get_model_recommendation("creative_director")
    assert rec["difficulty"] == "HARD"
    assert "model_id" in rec


def test_unknown_skill_defaults_to_easy():
    rec = get_model_recommendation("nonexistent_skill")
    assert rec["difficulty"] == "EASY"
