from core.identity.job_identity import generate_job_id, CrossSystemReference


def test_uuid_format():
    jid = generate_job_id()
    assert len(jid) == 36  # UUID v4 format
    assert jid.count("-") == 4


def test_uuid_unique():
    ids = {generate_job_id() for _ in range(10)}
    assert len(ids) == 10  # All unique


def test_cross_system_reference():
    ref = CrossSystemReference("test-123")
    assert ref.supabase_key == "test-123"
    assert ref.minio_prefix == "jobs/test-123/"
    assert ref.langfuse_trace_id == "job-test-123"
    assert ref.redis_key == "job:test-123"


def test_qdrant_filter():
    ref = CrossSystemReference("abc-def")
    assert ref.qdrant_filter == {"job_id": "abc-def"}


def test_minio_path():
    ref = CrossSystemReference("abc")
    assert ref.minio_path("output.png") == "jobs/abc/output.png"
    assert ref.minio_path("thumb.jpg") == "jobs/abc/thumb.jpg"
