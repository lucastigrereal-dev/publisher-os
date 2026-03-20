"""Publisher OS — GET /api/pm/status"""
import logging
from fastapi import APIRouter

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/pm", tags=["project_manager"])


@router.get("/status")
@router.get("/status/")
async def pm_status():
    """Status do Project Manager: jobs atrasados, falhas, slots vazios."""
    from skills.strategy.project_manager import ProjectManager
    pm = ProjectManager()
    return pm.check()


@router.post("/run")
@router.post("/run/")
async def pm_run():
    """Força execução do PM check e salva no Redis."""
    from skills.strategy.project_manager import ProjectManager
    pm = ProjectManager()
    return pm.check()
