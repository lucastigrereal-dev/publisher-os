from intelligence.schemas.crew_schemas import (
    StrategyOutput, CopyOutput, QualityOutput, SEOOutput, ScheduleOutput, ContentPackage
)


def test_strategy_output():
    s = StrategyOutput(tema_refinado="praias", conceito="Viagem família nordeste")
    assert s.tom == "inspiracional"
    assert s.formato == "carrossel"
    assert s.pagina == "afamiliatigrereal"
    assert s.trend_score == 0.0


def test_strategy_output_variacoes():
    s = StrategyOutput(
        tema_refinado="verão",
        conceito="Família na praia",
        variacoes=["emocional", "curiosidade", "contrarian"]
    )
    assert len(s.variacoes) == 3


def test_copy_output_min():
    c = CopyOutput(
        hook="Hook teste aqui",
        body="Corpo com mais de vinte chars sim senhor",
        cta="Salve agora!"
    )
    assert c.word_count == 0
    assert c.slides == []


def test_quality_output():
    q = QualityOutput(approved=True, brand_fit=90, composite_score=85)
    assert q.approved is True
    assert q.issues == []


def test_seo_output_defaults():
    s = SEOOutput()
    assert s.seo_score == 0
    assert s.hashtags == []


def test_schedule_output_defaults():
    s = ScheduleOutput()
    assert s.slot_confirmed is False
    assert s.golden_hour == ""


def test_content_package():
    pkg = ContentPackage(job_id="test-1", status="draft")
    assert pkg.strategy is None
    assert pkg.copy is None
    assert pkg.status == "draft"


def test_content_package_with_data():
    strategy = StrategyOutput(tema_refinado="test", conceito="test concept")
    pkg = ContentPackage(job_id="test-2", strategy=strategy)
    assert pkg.strategy.tema_refinado == "test"
