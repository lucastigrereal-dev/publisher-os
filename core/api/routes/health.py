"""Publisher OS — Rota de Health Check."""

from fastapi import APIRouter
from datetime import datetime

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/")
async def health_check():
    """Verifica a saúde do sistema."""
    return {
        "status": "healthy",
        "service": "Publisher OS API",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat()
    }
