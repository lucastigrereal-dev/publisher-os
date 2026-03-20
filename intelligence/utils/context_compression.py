"""
Comprime contexto entre handoffs de agentes.
Evita overflow de tokens quando resultado da task anterior é muito longo.
"""
import json
import logging

logger = logging.getLogger(__name__)

MAX_CONTEXT_CHARS = 3000  # Limite por handoff

def compress_context(data, max_chars: int = MAX_CONTEXT_CHARS) -> str:
    """Comprime dados pra caber no contexto do próximo agente."""
    if data is None:
        return ""

    text = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, default=str)

    if len(text) <= max_chars:
        return text

    # Estratégia 1: Se é JSON, pega só os campos principais
    try:
        obj = json.loads(text) if isinstance(text, str) else data
        if isinstance(obj, dict):
            priority_keys = ["hook", "body", "cta", "tema", "conceito", "score", "approved",
                           "hashtags", "feedback", "issues", "status"]
            compressed = {}
            current_size = 0
            for key in priority_keys:
                if key in obj:
                    val = str(obj[key])
                    if current_size + len(val) < max_chars:
                        compressed[key] = obj[key]
                        current_size += len(val)
            for key, val in obj.items():
                if key not in compressed:
                    val_str = str(val)
                    if current_size + len(val_str) < max_chars:
                        compressed[key] = val
                        current_size += len(val_str)
            return json.dumps(compressed, ensure_ascii=False)
    except Exception:
        pass

    # Estratégia 2: Trunca com indicador
    truncated = text[:max_chars - 50]
    return truncated + f"\n\n[... truncado, {len(text) - max_chars} chars omitidos]"


def compress_task_output(task_output) -> str:
    """Comprime output de uma CrewAI Task pra passar como contexto."""
    if hasattr(task_output, 'pydantic'):
        return compress_context(task_output.pydantic.model_dump())
    elif hasattr(task_output, 'raw'):
        return compress_context(task_output.raw)
    else:
        return compress_context(str(task_output))
