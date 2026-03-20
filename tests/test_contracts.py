import pytest
from core.contracts.examples.copywriter_contract import CopywriterInput, CopywriterOutput


def test_copywriter_input_valid():
    inp = CopywriterInput(topic="praias do nordeste", page_id="afamiliatigrereal")
    assert inp.topic == "praias do nordeste"
    assert inp.format_type == "carrossel"
    assert inp.tone == "inspirador"


def test_copywriter_input_required_fields():
    with pytest.raises(Exception):
        CopywriterInput(topic="praias do nordeste")  # page_id is required


def test_copywriter_output_valid():
    out = CopywriterOutput(
        hook="Teste hook aqui",
        body="Corpo do texto com mais de vinte caracteres sim",
        cta="Salve esse post!",
        hashtags=["viagem", "nordeste"],
        full_caption="Teste hook aqui\n\nCorpo do texto com mais de vinte caracteres sim\n\nSalve esse post!",
    )
    assert out.hook == "Teste hook aqui"
    assert len(out.hashtags) == 2
    assert out.char_count == 0  # default


def test_copywriter_output_char_count_default():
    out = CopywriterOutput(
        hook="Hook",
        body="Corpo do texto bem longo aqui mesmo",
        cta="Clica!",
        full_caption="Hook\n\nCorpo do texto bem longo aqui mesmo\n\nClica!",
    )
    assert out.estimated_reach_multiplier == 1.0  # default


def test_quality_report():
    from intelligence.quality.quality_gate import QualityReport
    r = QualityReport(
        brand_fit=90, clarity=85, hook_strength=75, humanness=80,
        platform_fit=82, novelty=65, conversion_intent=70
    )
    assert r.composite_score > 0
    assert r.decision in ("APPROVED", "APPROVED_HIGHLIGHT", "REFINE", "BLOCKED")
