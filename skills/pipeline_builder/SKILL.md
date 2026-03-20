# Skill: pipeline_builder

**Camada:** 3 — Orquestração & Agentes  
**Ferramenta Base:** `LangGraph` / `PipelineBuilder`  
**Versão:** 2.0.0

## Descrição

Constrói e valida pipelines de produção de conteúdo dinamicamente a partir de definições JSON. Permite criar fluxos personalizados sem modificar o código do orquestrador.

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `build_pipeline` | Constrói pipeline executável | `pipeline_definition: dict` |
| `validate_pipeline_definition` | Valida estrutura do pipeline | `pipeline_definition: dict` |

## Formato de Definição de Pipeline

```json
{
  "name": "meu_pipeline",
  "description": "Descrição do pipeline",
  "steps": [
    {
      "skill": "download",
      "action": "download_video",
      "inputs": {"url": "{{mission.url}}"}
    },
    {
      "skill": "transcribe",
      "action": "transcribe",
      "inputs": {"audio_path": "{{steps.download.output}}"}
    }
  ]
}
```

## Exemplo de Uso

```python
from core.orchestrator.builder import PipelineBuilder

builder = PipelineBuilder(available_skills)
result = builder.build_pipeline(pipeline_definition)
```
