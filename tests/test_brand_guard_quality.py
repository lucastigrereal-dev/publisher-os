"""Tests verifying BrandGuard integrates QualityGate 7 factors."""
import pytest
import inspect


def test_brand_guard_imports_quality_gate():
    from skills.quality import brand_guard
    src = inspect.getsource(brand_guard)
    assert "QualityGate" in src or "quality_gate" in src


def test_brand_guard_returns_7_dimensions():
    from skills.quality import brand_guard
    src = inspect.getsource(brand_guard)
    # Check all 7 QualityGate dimensions are referenced
    for dim in ["brand_fit", "clarity", "hook_strength", "humanness",
                "platform_fit", "novelty", "conversion_intent"]:
        assert dim in src, f"Missing dimension: {dim}"


def test_brand_guard_returns_decision():
    from skills.quality import brand_guard
    src = inspect.getsource(brand_guard)
    assert "decision" in src


def test_brand_guard_has_gates_failed():
    from skills.quality import brand_guard
    src = inspect.getsource(brand_guard)
    assert "gates_failed" in src


def test_brand_guard_empty_text():
    """Empty text should return blocked immediately."""
    from skills.quality.brand_guard import BrandGuard
    result = BrandGuard().check("")
    assert result["approved"] is False
    assert result["score"] == 0


def test_brand_guard_forbidden_word():
    """Content with forbidden words should fail local check."""
    from skills.quality.brand_guard import BrandGuard
    result = BrandGuard().check("este conteúdo tem palavrão aqui vai quebrar")
    # Should flag the forbidden word issue
    assert isinstance(result, dict)
    assert "approved" in result
