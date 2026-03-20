from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from intelligence.flows.content_flow import ContentProductionFlow, ContentFlowState
import uuid
import redis
import json

router = APIRouter(prefix="/api/v2", tags=["Flows"])
r = redis.Redis(host="redis", port=6379, decode_responses=True)

class FlowRequest(BaseModel):
    tema: str
    pagina: str = "afamiliatigrereal"
    formato: str = "carrossel"

@router.post("/content/produce")
async def produce_content(request: FlowRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())[:8]

    r.hset(f"flow:{job_id}", mapping={"status": "queued", "tema": request.tema, "pagina": request.pagina, "formato": request.formato})

    def _run():
        try:
            r.hset(f"flow:{job_id}", "status", "running")
            flow = ContentProductionFlow()
            flow.state.tema = request.tema
            flow.state.pagina = request.pagina
            flow.state.formato = request.formato
            flow.state.job_id = job_id

            flow.kickoff()

            r.hset(f"flow:{job_id}", mapping={
                "status": "completed",
                "result": json.dumps({
                    "copy": str(flow.state.copy_result)[:500],
                    "brand_score": flow.state.brand_score,
                    "scheduled": flow.state.scheduled_at
                }, ensure_ascii=False)
            })
        except Exception as e:
            r.hset(f"flow:{job_id}", mapping={"status": "failed", "error": str(e)})

    background_tasks.add_task(_run)
    return {"job_id": job_id, "status": "queued", "type": "flow_v2"}

@router.get("/content/{job_id}/status")
async def flow_status(job_id: str):
    data = r.hgetall(f"flow:{job_id}")
    if not data:
        return {"error": "Not found"}
    return data
