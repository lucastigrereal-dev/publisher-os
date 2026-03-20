"""Extended schema tests for crew_schemas module."""
import pytest
from intelligence.schemas.crew_schemas import (
    StrategyOutput, CopyOutput, QualityOutput, SEOOutput, ScheduleOutput, ContentPackage
)


def test_content_package_empty_job():
    pkg = ContentPackage(job_id="test-job")
    assert pkg.job_id == "test-job"
    assert pkg.status == "draft"
    assert pkg.strategy is None
    assert pkg.copy is None


def test_content_package_with_strategy():
    s = StrategyOutput(tema_refinado="nordeste", conceito="Viagem barata")
    pkg = ContentPackage(job_id="j1", strategy=s)
    assert pkg.strategy.tema_refinado == "nordeste"


def test_quality_output_all_fields():
    q = QualityOutput(
        approved=True, brand_fit=90, clarity=85, hook_strength=80,
        humanness=82, platform_fit=85, novelty=70, conversion_intent=75,
        composite_score=84.5
    )
    assert q.approved is True
    assert q.composite_score == 84.5


def test_seo_output_defaults():
    seo = SEOOutput()
    assert seo.seo_score == 0
    assert isinstance(seo.hashtags, list)


def test_schedule_output_not_confirmed_by_default():
    sch = ScheduleOutput()
    assert sch.slot_confirmed is False


def test_copy_output_hashtags_default_empty():
    c = CopyOutput(
        hook="Hook aqui com texto suficiente",
        body="Corpo completo com mais de vinte caracteres aqui",
        cta="Salve agora!"
    )
    assert c.hashtags == []
    assert c.slides == []


def test_strategy_output_requires_tema():
    with pytest.raises(Exception):
        StrategyOutput(conceito="Viagem")  # tema_refinado é required


def test_copy_output_requires_hook():
    with pytest.raises(Exception):
        CopyOutput(body="corpo aqui completo", cta="Salve!")  # hook required
