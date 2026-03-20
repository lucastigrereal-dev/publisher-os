"""Tests for QualityGate 7-factor quality evaluation."""
import pytest
from intelligence.quality.quality_gate import QualityReport, QualityDimension


def test_approved():
    r = QualityReport(brand_fit=90, clarity=85, hook_strength=80, humanness=80,
                      platform_fit=82, novelty=70, conversion_intent=75)
    assert r.decision in ("APPROVED", "APPROVED_HIGHLIGHT")


def test_blocked_low_brand_fit():
    r = QualityReport(brand_fit=40, clarity=85, hook_strength=80, humanness=80,
                      platform_fit=82, novelty=70, conversion_intent=75)
    assert r.decision == "BLOCKED"


def test_refine_when_clarity_low():
    r = QualityReport(brand_fit=90, clarity=50, hook_strength=50, humanness=50,
                      platform_fit=50, novelty=50, conversion_intent=50)
    assert r.decision == "REFINE"


def test_score_range_perfect():
    r = QualityReport(brand_fit=100, clarity=100, hook_strength=100, humanness=100,
                      platform_fit=100, novelty=100, conversion_intent=100)
    assert 99 <= r.composite_score <= 100


def test_score_range_zero():
    r = QualityReport(brand_fit=0, clarity=0, hook_strength=0, humanness=0,
                      platform_fit=0, novelty=0, conversion_intent=0)
    assert r.composite_score == 0


def test_7_dimensions():
    r = QualityReport(brand_fit=50, clarity=50, hook_strength=50, humanness=50,
                      platform_fit=50, novelty=50, conversion_intent=50)
    assert len(r.dimensions) == 7


def test_approved_highlight_high_score():
    r = QualityReport(brand_fit=95, clarity=90, hook_strength=90, humanness=90,
                      platform_fit=90, novelty=85, conversion_intent=80)
    assert r.decision == "APPROVED_HIGHLIGHT"


def test_gates_failed_empty_when_all_pass():
    r = QualityReport(brand_fit=90, clarity=80, hook_strength=80, humanness=80,
                      platform_fit=85, novelty=65, conversion_intent=70)
    assert r.gates_failed == []


def test_gates_failed_when_brand_low():
    r = QualityReport(brand_fit=50, clarity=80, hook_strength=80, humanness=80,
                      platform_fit=85, novelty=65, conversion_intent=70)
    failed_names = [d.name for d in r.gates_failed]
    assert "brand_fit" in failed_names


def test_composite_score_uses_weights():
    # brand_fit weight=0.25, hook_strength=0.20 — higher brand_fit = higher score
    r1 = QualityReport(brand_fit=100, clarity=50, hook_strength=50, humanness=50,
                       platform_fit=50, novelty=50, conversion_intent=50)
    r2 = QualityReport(brand_fit=50, clarity=50, hook_strength=100, humanness=50,
                       platform_fit=50, novelty=50, conversion_intent=50)
    assert r1.composite_score > r2.composite_score  # brand_fit weight > hook_strength weight


def test_content_type_affects_hook_gate():
    # reel requires hook_strength >= 80
    r_reel = QualityReport(brand_fit=90, clarity=80, hook_strength=75, humanness=80,
                           platform_fit=85, novelty=65, conversion_intent=70, content_type="reel")
    r_carrossel = QualityReport(brand_fit=90, clarity=80, hook_strength=75, humanness=80,
                                platform_fit=85, novelty=65, conversion_intent=70, content_type="carrossel")
    reel_dims = {d.name: d for d in r_reel.dimensions}
    car_dims = {d.name: d for d in r_carrossel.dimensions}
    assert reel_dims["hook_strength"].gate_threshold > car_dims["hook_strength"].gate_threshold


def test_quality_dimension_fields():
    d = QualityDimension(name="brand_fit", score=90.0, gate_threshold=85.0, action="block")
    assert d.name == "brand_fit"
    assert d.score == 90.0
    assert d.gate_threshold == 85.0
    assert d.action == "block"
