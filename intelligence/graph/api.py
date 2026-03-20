from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel
from intelligence.graph.content_pipeline import run_langgraph_pipeline, approve_job
import redis
import uuid
import json

router = APIRouter(prefix="/api/v3", tags=["LangGraph"])
r = redis.Redis(host="redis", port=6379, decode_responses=True)

class GraphRunRequest(BaseModel):
    topic: str
    page_id: str = "afamiliatigrereal"
    pipeline_type: str = "carrossel"

class ApproveRequest(BaseModel):
    approved: bool
    feedback: str = ""

@router.post("/pipeline/run")
async def run_pipeline(request: GraphRunRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())[:8]
    def _run():
        try:
            run_langgraph_pipeline(job_id, request.page_id, request.topic, request.pipeline_type)
            try:
                from intelligence.gamification.xp_system import award_xp
                award_xp("content_produced")
            except Exception:
                pass
        except Exception as e:
            r.hset(f"graph:{job_id}", mapping={"status": "failed", "error": str(e)})

    background_tasks.add_task(_run)
    return {"job_id": job_id, "status": "queued", "type": "langgraph_v3"}

@router.post("/pipeline/{job_id}/approve")
async def approve_pipeline(job_id: str, request: ApproveRequest):
    data = r.hgetall(f"graph:{job_id}")
    if not data:
        raise HTTPException(404, f"Job {job_id} not found")
    result = approve_job(job_id, request.approved, request.feedback)
    return {"job_id": job_id, "status": "approved" if request.approved else "revision", "result": str(result)[:500]}

@router.get("/pipeline/{job_id}/status")
async def pipeline_status(job_id: str):
    data = r.hgetall(f"graph:{job_id}")
    if not data:
        raise HTTPException(404, f"Job {job_id} not found")
    return data

@router.get("/pipeline/active")
async def active_pipelines():
    keys = r.keys("graph:*")
    pipelines = []
    for k in sorted(keys, reverse=True)[:20]:
        data = r.hgetall(k)
        data["job_id"] = k.replace("graph:", "")
        pipelines.append(data)
    return {"pipelines": pipelines, "total": len(pipelines)}
