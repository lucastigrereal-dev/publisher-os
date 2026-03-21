"""Publisher OS — POST /api/command
Recebe texto em linguagem natural, parseia com LLM, cria JobPayloads, empurra pra Redis."""

import os
import json
import logging
import uuid
from datetime import datetime
from typing import List

import redis
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from litellm import completion

from core.job_payload import JobPayload, JobType, QualityMode, JobStatus

logger = logging.getLogger("publisher-os-command")

router = APIRouter(prefix="/api", tags=["command"])

# --- Redis ---
REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")
_redis = None


def get_redis():
    global _redis
    if _redis is None:
        _redis = redis.from_url(REDIS_URL, decode_responses=True)
    return _redis


# --- LiteLLM proxy ---
PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")

# --- Custo estimado por tipo de job ---
COST_MAP = {
    "youtube_to_shorts": 0.00,
    "carousel": 0.00,
    "copy_multi": 0.00,
    "reel_from_scratch": 0.00,
    "repost": 0.00,
    "ideia_multiformato": 0.00,
    "custom": 0.01,
}

PARSE_SYSTEM = """Você é o parser de comandos do Publisher OS.
Dado um comando em linguagem natural, extraia EXATAMENTE:

Tipos válidos: youtube_to_shorts, carousel, copy_multi, reel_from_scratch, repost, ideia_multiformato
- "reel", "reels", "short faceless" → reel_from_scratch
- "carrossel", "carousel" → carousel
- "shorts do youtube", "corta o video" → youtube_to_shorts
- "ideia", "conteúdo multi", "pacote" → ideia_multiformato
- "copy", "legenda", "texto multi" → copy_multi
- "repost", "repostar", "reposta" → repost (extraia a URL para input_url se presente)

Responda APENAS com JSON válido:
{
  "jobs": [
    {
      "type": "reel_from_scratch",
      "topic": "o tema extraído",
      "num_outputs": 3,
      "platforms": ["instagram", "tiktok"],
      "input_url": null
    }
  ]
}

Se o comando pedir N itens (ex: "3 reels"), gere 1 job com num_outputs=N.
Se mencionar URL do YouTube, type=youtube_to_shorts e input_url=a_url.
Se o comando for "reposta URL" ou "repost URL", type=repost e input_url=a_url.
Se não souber o tipo, use "ideia_multiformato"."""


# --- Request/Response models ---
class CommandRequest(BaseModel):
    command: str
    quality_mode: str = "BALANCED"


class JobResult(BaseModel):
    job_id: str
    type: str
    topic: str
    num_outputs: int
    estimated_cost: float
    status: str


class CommandResponse(BaseModel):
    ok: bool
    jobs: List[JobResult]
    queue_depth: int


# --- Parser ---
def parse_single(text: str) -> list[dict]:
    """Parseia um unico comando via LLM."""
    resp = completion(
        model="openai/cloud-cheap",
        api_base=PROXY_BASE,
        api_key=PROXY_KEY,
        messages=[
            {"role": "system", "content": PARSE_SYSTEM},
            {"role": "user", "content": text},
        ],
        response_format={"type": "json_object"},
        max_tokens=500,
        temperature=0.1,
    )
    raw = json.loads(resp.choices[0].message.content.strip())
    return raw.get("jobs", [raw] if "type" in raw else [])


def parse_command(text: str) -> list[dict]:
    """Suporta batch: separa por ; ou , e parseia cada parte."""
    # Detecta batch (delimitado por ;)
    parts = [p.strip() for p in text.split(";") if p.strip()]
    if len(parts) <= 1:
        return parse_single(text)

    all_jobs = []
    for part in parts:
        try:
            jobs = parse_single(part)
            all_jobs.extend(jobs)
        except Exception as e:
            logger.warning(f"Batch parse error for '{part}': {e}")
    return all_jobs


# --- Endpoint ---
@router.post("/command", response_model=CommandResponse)
async def handle_command(req: CommandRequest):
    """Recebe comando em linguagem natural, parseia, enfileira no Redis."""
    try:
        parsed_jobs = parse_command(req.command)
    except Exception as e:
        logger.error(f"Parse error: {e}")
        raise HTTPException(status_code=422, detail=f"Não consegui entender o comando: {e}")

    if not parsed_jobs:
        raise HTTPException(status_code=422, detail="Nenhum job detectado no comando.")

    # Validar quality_mode
    try:
        qm = QualityMode(req.quality_mode)
    except ValueError:
        qm = QualityMode.BALANCED

    r = get_redis()
    results = []

    for pj in parsed_jobs:
        # Normalizar type
        raw_type = pj.get("type", "ideia_multiformato")
        try:
            jtype = JobType(raw_type)
        except ValueError:
            jtype = JobType.IDEIA_MULTIFORMATO

        payload = JobPayload(
            type=jtype,
            topic=pj.get("topic") or req.command,
            input_url=pj.get("input_url"),
            platforms=pj.get("platforms") or ["instagram"],
            quality_mode=qm,
            num_outputs=pj.get("num_outputs") or 1,
            estimated_cost=COST_MAP.get(jtype.value, 0.01),
        )

        # Push para Redis
        r.rpush("publisher:jobs", payload.model_dump_json())
        r.hset(f"publisher:job:{payload.id}", mapping={
            "payload": payload.model_dump_json(),
            "status": "pending",
            "created_at": datetime.utcnow().isoformat(),
        })

        results.append(JobResult(
            job_id=payload.id,
            type=payload.type,
            topic=payload.topic or "",
            num_outputs=payload.num_outputs,
            estimated_cost=payload.estimated_cost,
            status="pending",
        ))

        logger.info(f"Job enfileirado: {payload.id} type={payload.type} topic={payload.topic}")

    queue_depth = r.llen("publisher:jobs")
    return CommandResponse(ok=True, jobs=results, queue_depth=queue_depth)
