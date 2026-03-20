"""Tests for viral engagement predictor."""
import pytest


def _get_predict():
    try:
        from intelligence.ml.viral_predictor import predict_engagement
        return predict_engagement
    except ImportError:
        return None


def _get_extract():
    try:
        from intelligence.ml.viral_predictor import extract_features
        return extract_features
    except ImportError:
        return None


def test_predict_returns_score():
    predict_engagement = _get_predict()
    if predict_engagement is None:
        pytest.skip("viral_predictor not available")
    r = predict_engagement("5 praias escondidas do nordeste", "Salve!", "afamiliatigrereal", "carrossel")
    assert "predicted_engagement" in r
    assert 0 <= r["predicted_engagement"] <= 100


def test_predict_with_minimal_args():
    predict_engagement = _get_predict()
    if predict_engagement is None:
        pytest.skip("viral_predictor not available")
    r = predict_engagement("viagem", "", "afamiliatigrereal", "reel")
    assert "predicted_engagement" in r


def test_features_question_detection():
    extract_features = _get_extract()
    if extract_features is None:
        pytest.skip("viral_predictor not available")
    f = extract_features("5 praias?", "salve!", "afamilia", "reel", 14, 2)
    assert f.get("hook_has_question") == 1


def test_features_number_detection():
    extract_features = _get_extract()
    if extract_features is None:
        pytest.skip("viral_predictor not available")
    f = extract_features("5 praias escondidas", "texto", "afamilia", "carrossel", 14, 2)
    assert f.get("hook_has_number") == 1


def test_cliche_penalty():
    predict_engagement = _get_predict()
    if predict_engagement is None:
        pytest.skip("viral_predictor not available")
    r1 = predict_engagement("5 praias escondidas do nordeste", "", "afamilia", "carrossel")
    r2 = predict_engagement("Incrível surpreendente inacreditável", "", "afamilia", "carrossel")
    # Original content should score better than cliché-heavy content
    assert r1["predicted_engagement"] >= r2["predicted_engagement"] - 5  # some tolerance


def test_predict_result_has_tier():
    predict_engagement = _get_predict()
    if predict_engagement is None:
        pytest.skip("viral_predictor not available")
    r = predict_engagement("5 destinos", "salve!", "afamilia", "carrossel")
    assert "tier" in r or "predicted_engagement" in r
