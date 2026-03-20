"""
Publisher OS — Skill Factory Super
Meta-skill que cria novas skills sob demanda a partir de linguagem natural.
Gera: descrição, JSON Schema I/O, skeleton Python, entrada no registry.
"""
import os
import json
from typing import Optional, Dict, Any, List
from litellm import completion
from pydantic import BaseModel

PROXY_BASE = os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
PROXY_KEY = os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")


class SkillSpec(BaseModel):
    nome: str
    categoria: str
    descricao_curta: str
    descricao_detalhada: str
    backend_sugerido: Dict[str, Any]
    perfil_custo: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    exemplos_uso: List[str]
    instrucoes_claude: str
    skeleton_python: str
    registry_entry: str
    observacoes_risco: str


SYSTEM_PROMPT = """Você é o Skill Factory do Publisher OS — um sistema que cria specs completas de novas skills.

Dado um pedido em linguagem natural, você deve gerar uma skill completa no formato JSON com:
- nome (snake_case)
- categoria (video_curto, carrossel, analytics, infra, strategy, meta)
- descricao_curta (1-2 frases)
- descricao_detalhada (contexto, limitações, casos de uso)
- backend_sugerido (usa_postgres, usa_supabase, usa_n8n, usa_gpu, servicos_externos[])
- perfil_custo (low_cost, balanced, premium)
- input_schema (JSON Schema completo)
- output_schema (JSON Schema completo)
- exemplos_uso (3 frases em português para o usuário falar pro Claude)
- instrucoes_claude (quando e como chamar a skill)
- skeleton_python (código Python com FastAPI route + handler)
- registry_entry (YAML para skills-registry.yaml)
- observacoes_risco (TOS, custo, GPU, dependências)

O sistema roda em ROG Strix G16 com RTX 8GB, Docker, Ollama (Qwen2.5), LiteLLM, n8n, Supabase, Redis, Minio.
Skills existentes: download, transcribe, clip, subtitle, tts, hook, caption, script, carousel, footage, publish, repost, trends, humanizer.
Responda APENAS com JSON válido, sem markdown."""


class SkillFactory:
    def __init__(self):
        self.model = "openai/local-fast"

    def create_skill(self, descricao: str, categoria: str = "",
                     pode_gpu: bool = False, custo: str = "balanced",
                     restricoes: Optional[Dict] = None,
                     inputs_conhecidos: Optional[List] = None,
                     outputs_conhecidos: Optional[List] = None) -> Dict[str, Any]:

        user_prompt = f"""Crie uma skill completa para o Publisher OS:

PEDIDO: {descricao}
CATEGORIA SUGERIDA: {categoria or 'auto-detectar'}
PODE USAR GPU: {pode_gpu}
PERFIL DE CUSTO: {custo}
RESTRIÇÕES: {json.dumps(restricoes or {}, ensure_ascii=False)}
INPUTS JÁ DEFINIDOS: {json.dumps(inputs_conhecidos or [], ensure_ascii=False)}
OUTPUTS JÁ DEFINIDOS: {json.dumps(outputs_conhecidos or [], ensure_ascii=False)}

Gere o JSON completo da skill."""

        try:
            response = completion(
                model=self.model,
                api_base=PROXY_BASE,
                api_key=PROXY_KEY,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                max_tokens=4000
            )
            result = json.loads(response.choices[0].message.content.strip())
            return {"success": True, "skill": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_skill_files(self, spec: Dict, base_path: str = "skills") -> Dict[str, str]:
        """Gera os arquivos reais da skill no filesystem."""
        nome = spec.get("nome", "nova_skill")
        categoria = spec.get("categoria", "custom")

        # Skeleton Python
        skeleton = spec.get("skeleton_python", "")
        if not skeleton:
            skeleton = self._generate_skeleton(spec)

        # Registry entry
        registry = spec.get("registry_entry", "")
        if not registry:
            registry = self._generate_registry(spec)

        # SKILL.md
        skill_md = self._generate_skill_md(spec)

        return {
            f"{base_path}/{categoria}/{nome}.py": skeleton,
            f"{base_path}/{categoria}/{nome}_SKILL.md": skill_md,
            "registry_entry": registry
        }

    def _generate_skeleton(self, spec: Dict) -> str:
        nome = spec.get("nome", "nova_skill")
        desc = spec.get("descricao_curta", "")
        return f'''"""
Publisher OS — Skill: {nome}
{desc}
Gerada automaticamente pela Skill Factory.
"""
import json
from typing import Dict, Any, Optional
from litellm import completion
from core.policy_engine import get_engine


class {self._to_class_name(nome)}:
    def __init__(self):
        self.engine = get_engine()

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Executa a skill com o payload recebido."""
        model = self.engine.choose_model("{spec.get('perfil_custo', 'caption')}")

        # TODO: Implementar lógica específica
        # 1. Validar inputs
        # 2. Chamar LLM ou serviço externo
        # 3. Processar resultado
        # 4. Retornar no formato output_schema

        raise NotImplementedError("Skill precisa de implementação")
'''

    def _generate_skill_md(self, spec: Dict) -> str:
        nome = spec.get("nome", "nova_skill")
        desc = spec.get("descricao_detalhada", spec.get("descricao_curta", ""))
        exemplos = spec.get("exemplos_uso", [])
        return f"""# {nome}

## Descrição
{desc}

## Categoria
{spec.get('categoria', 'custom')}

## Perfil de custo
{spec.get('perfil_custo', 'balanced')}

## Input Schema
```json
{json.dumps(spec.get('input_schema', {}), indent=2, ensure_ascii=False)}
```

## Output Schema
```json
{json.dumps(spec.get('output_schema', {}), indent=2, ensure_ascii=False)}
```

## Exemplos de uso
{chr(10).join(f'- "{e}"' for e in exemplos)}

## Instruções para Claude
{spec.get('instrucoes_claude', '')}

## Riscos
{spec.get('observacoes_risco', 'Nenhum identificado.')}
"""

    def _generate_registry(self, spec: Dict) -> str:
        nome = spec.get("nome", "nova_skill")
        return f"""  - name: {nome}
    module: skills.{spec.get('categoria', 'custom')}.{nome}
    class: {self._to_class_name(nome)}
    tier: {spec.get('categoria', 'expansion')}
    lifecycle: experimental
    needs_gpu: {str(spec.get('backend_sugerido', {}).get('usa_gpu', False)).lower()}
    task_type: {spec.get('perfil_custo', 'caption')}
    avg_cost_usd: 0.02
    description: "{spec.get('descricao_curta', '')}"
"""

    @staticmethod
    def _to_class_name(snake: str) -> str:
        return "".join(w.capitalize() for w in snake.split("_"))
