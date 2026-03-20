# Publisher OS — Source of Truth

## Arquitetura

- **Container**: publisher-os-publisher-core-1
- **API Base**: http://localhost:8000
- **Stack**: Python + CrewAI + FastAPI + Redis + Supabase

## State Machine de Jobs
Estados: drafted → queued → running → awaiting_review → awaiting_approval → approved → scheduled → published

## Contratos de Skills
Todas as skills herdam de SkillContract com: schema Pydantic, timeout, retry, fallback, métricas.

## Policy Engine v2
Select model baseado em SKILL_DIFFICULTY_MAP:
- easy: local (qwen) | medium: cloud-cheap | hard/creative: cloud-strong

## Crews
- content_production: 5 agentes (researcher, copywriter, visual_director, quality_analyst, publisher)
