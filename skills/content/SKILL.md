# Skill: content

**Camada:** 7 — Geração de Conteúdo & Design  
**Ferramenta Base:** `LiteLLM` / `Instructor` / `Outlines`  
**Versão:** 2.0.0

## Descrição

Motor de geração de conteúdo textual do Publisher OS. Responsável por criar roteiros, hooks, legendas, CTAs, capítulos e qualquer copy para múltiplas plataformas. Utiliza LLMs via LiteLLM com saída estruturada via Instructor.

## Módulos

| Módulo | Arquivo | Função |
|--------|---------|--------|
| `ScriptWriter` | `script_writer.py` | Roteiros, hooks, copy multi-plataforma |
| `ChapterGenerator` | `chapter_generator.py` | Capítulos para YouTube |
| `Parser` | `parser.py` | Extração estruturada de dados de LLMs |

## Ações Disponíveis

### ScriptWriter
| Ação | Parâmetros |
|------|------------|
| `write_reel_script` | `topic: str`, `index: int` |
| `generate_carousel_content` | `topic: str`, `keywords: list` |
| `generate_caption` | `topic: str`, `slides: list` |
| `generate_multiplatform_caption` | `script: dict`, `topic: str` |
| `find_interesting_moments` | `transcription: dict`, `num_moments: int` |
| `analyze_viral_potential` | `video_path: str` |
| `adapt_for_platform` | `content: str`, `platform: str` |
| `derive_multiplatform_copy` | `base_script: str`, `topic: str` |

## Exemplo de Uso

```python
from skills.content.script_writer import ScriptWriter

writer = ScriptWriter()
script = writer.write_reel_script("7 erros de hotéis no Instagram", index=0)
print(script["text"])
print(script["hook"])
print(script["visual_prompts"])
```

## Dependências

- `litellm >= 1.0.0`
- `instructor >= 0.4.0`
- `outlines >= 0.0.22`
- `pydantic >= 2.5.0`

## Configuração

```env
LITELLM_PROXY_URL=http://localhost:4000
OLLAMA_BASE_URL=http://localhost:11434
```
