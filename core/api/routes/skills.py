"""Publisher OS — GET /api/skills (lê do skills-registry.yaml)."""

import yaml
import logging
from pathlib import Path
from fastapi import APIRouter, HTTPException

logger = logging.getLogger("publisher-os-skills-api")

router = APIRouter(prefix="/api/skills", tags=["skills"])

REGISTRY_PATH = Path(__file__).parent.parent.parent.parent / "skills-registry.yaml"


def load_registry():
    if REGISTRY_PATH.exists():
        with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


@router.get("")
@router.get("/")
async def list_skills():
    """Lista todas as skills do registry."""
    reg = load_registry()
    skills = reg.get("skills", [])
    return {
        "skills": [
            {
                "name": s.get("name"),
                "description": s.get("description", ""),
                "tier": s.get("tier", ""),
                "lifecycle": s.get("lifecycle", ""),
                "needs_gpu": s.get("needs_gpu", False),
                "task_type": s.get("task_type", ""),
                "avg_cost_usd": s.get("avg_cost_usd", 0),
            }
            for s in skills
        ],
        "total": len(skills),
    }


@router.get("/{skill_name}")
async def get_skill(skill_name: str):
    """Retorna detalhes de uma skill."""
    reg = load_registry()
    skill = next((s for s in reg.get("skills", []) if s.get("name") == skill_name), None)
    if not skill:
        raise HTTPException(status_code=404, detail=f"Skill '{skill_name}' nao encontrada")
    return skill
