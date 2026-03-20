"""Publisher OS — Database connection pool pro Supabase/Postgres."""
import os
import json
import logging
import psycopg2
from psycopg2.extras import RealDictCursor

logger = logging.getLogger(__name__)

DB_HOST = os.environ.get("DB_HOST", "supabase-db")
DB_PORT = int(os.environ.get("DB_PORT", "5432"))
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("SUPABASE_DB_PASSWORD", "postgres")
DB_NAME = os.environ.get("DB_NAME", "postgres")


def get_db():
    return psycopg2.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER,
        password=DB_PASS, dbname=DB_NAME,
        cursor_factory=RealDictCursor,
    )


def query(sql, params=None):
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            if cur.description:
                return cur.fetchall()
            conn.commit()
            return None


def upsert_job(job_data: dict) -> str:
    """Upsert job no Supabase usando o UUID real do job."""
    job_id = job_data.get("id")
    if not job_id:
        return ""
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO jobs (id, type, topic, status, quality_mode, platforms, estimated_cost, created_at)
               VALUES (%s::uuid, %s, %s, %s, %s, %s::jsonb, %s, now())
               ON CONFLICT (id) DO UPDATE SET
                 status = EXCLUDED.status,
                 quality_mode = EXCLUDED.quality_mode,
                 platforms = EXCLUDED.platforms,
                 estimated_cost = EXCLUDED.estimated_cost""",
            (job_id, job_data.get("type"), job_data.get("topic"),
             job_data.get("status", "pending"), job_data.get("quality_mode", "BALANCED"),
             json.dumps(job_data.get("platforms", [])), job_data.get("estimated_cost", 0))
        )
        conn.commit()
        cur.close()
        return job_id
    finally:
        conn.close()


# Keep old name as alias for backward compat
def insert_job(job_data: dict) -> str:
    return upsert_job(job_data)


def finish_job(job_id: str, status: str, result: dict = None, error: str = None):
    """Atualiza status final de um job pelo UUID real."""
    if not job_id:
        return
    conn = get_db()
    try:
        cur = conn.cursor()
        if status == "done" and result:
            cur.execute(
                """UPDATE jobs SET status=%s, result=%s::jsonb, finished_at=now()
                   WHERE id=%s::uuid""",
                (status, json.dumps(result, default=str, ensure_ascii=False)[:10000], job_id)
            )
        elif status == "failed":
            cur.execute(
                """UPDATE jobs SET status=%s, error=%s, finished_at=now()
                   WHERE id=%s::uuid""",
                (status, (error or "")[:1000], job_id)
            )
        else:
            cur.execute(
                "UPDATE jobs SET status=%s, started_at=now() WHERE id=%s::uuid",
                (status, job_id)
            )
        conn.commit()
        cur.close()
    finally:
        conn.close()


# Keep old name as alias
def update_job_status(job_id: str, status: str, result: dict = None, error: str = None):
    return finish_job(job_id, status, result=result, error=error)


def insert_llm_cost(model: str, cost_usd: float, job_id: str = None,
                    skill_name: str = None, input_tokens: int = 0, output_tokens: int = 0,
                    provider: str = "local"):
    """Registra custo de chamada LLM."""
    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO llm_costs (model, provider, input_tokens, output_tokens,
                                      cost_usd, job_id, skill_name)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (model, provider, input_tokens, output_tokens, cost_usd,
             job_id if job_id else None, skill_name)
        )
        conn.commit()
        cur.close()
    finally:
        conn.close()


def insert_output(job_id: str, file_path: str, file_type: str, platform: str = None):
    """Registra output gerado."""
    with get_db() as conn:
        with conn.cursor() as cur:
            import os as _os
            size = 0
            try:
                size = _os.path.getsize(file_path)
            except Exception:
                pass
            cur.execute(
                """INSERT INTO outputs (job_id, type, platform, file_path, file_size)
                   VALUES (%s, %s, %s, %s, %s)""",
                (job_id if job_id else None, file_type, platform, file_path, size)
            )
            conn.commit()
