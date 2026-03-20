import uuid
from datetime import datetime
from typing import Optional

def generate_job_id() -> str:
    return str(uuid.uuid4())

class CrossSystemReference:
    """Mesmo ID em Supabase + MinIO + Qdrant + Langfuse + Redis."""
    def __init__(self, job_id: str):
        self.job_id = job_id

    @property
    def supabase_key(self) -> str:
        return self.job_id

    @property
    def minio_prefix(self) -> str:
        return f"jobs/{self.job_id}/"

    def minio_path(self, filename: str) -> str:
        return f"{self.minio_prefix}{filename}"

    @property
    def qdrant_filter(self) -> dict:
        return {"job_id": self.job_id}

    @property
    def langfuse_trace_id(self) -> str:
        return f"job-{self.job_id}"

    @property
    def redis_key(self) -> str:
        return f"job:{self.job_id}"
