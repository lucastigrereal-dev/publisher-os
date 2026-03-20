# PUBLISHER OS v4 — SISTEMA VALIDADO E MELHORADO
## Análise das 80+ otimizações + 40 skills + consolidação final
## 17 de Março de 2026

---

## VEREDITO DAS 80+ OTIMIZAÇÕES DO PERPLEXITY

Li cada uma. Separei em 3 pilhas: OURO, BOM MAS DEPOIS, e EXCESSO.

### OURO — Implementar (20 ideias que mudam o jogo)

1. **skills-registry.yaml** — Lista central de todas as skills com maturidade, custo, GPU. O Publisher OS final NÃO tem isso. Precisa.

2. **Skill spec padrão Pydantic** — input_schema, output_schema, cost_profile, needs_gpu. As 40 skills do Perplexity já vêm com JSON Schema. Isso é o contrato entre skills.

3. **Policy engine** (core/policy_engine.py) — Decide qual skill e modelo chamar baseado em custo, hardware, modo. Isso SUBSTITUI a lógica hardcoded nos grafos LangGraph.

4. **Modos de operação** — LOW_COST (tudo local), BALANCED (local + Groq), PREMIUM (Claude/GPT). Um flag muda o comportamento do sistema inteiro. Genial.

5. **Formato job_payload padronizado** — { type, topic, input_url, platform, quality_profile }. Hoje cada pipeline tem formato diferente. Padronizar economiza semanas de debug.

6. **Fila Redis explícita** — publisher:jobs:pending/processing/done. A API ainda usa dict em memória em alguns lugares. Redis resolve.

7. **Skill lifecycle** — experimental → beta → production. Policy engine só usa production no dia a dia. Protege contra skills quebradas.

8. **Skills de aprovação humana padronizadas** — Toda skill que precisa de review escreve approval_request no Supabase + notifica via Telegram/WhatsApp.

9. **Skills de aprendizagem** — Gravar hooks/legendas que performaram bem no Qdrant. Sistema fica mais inteligente com o tempo.

10. **Skills de post-mortem** — Analisar jobs que floparam e gerar insights. Feedback loop real, não simulado.

11. **Docker --profile cpu|gpu** — Switch entre perfil com GPU e sem. Resolve o problema do Docker Compose atual ter serviços GPU demais.

12. **MCP server próprio do Publisher OS** — Uma porta única pra Claude Code, Cowork, Open WebUI falarem com o sistema. Isso é a INTERFACE do JARVIS.

13. **Clients/ com configs por negócio** — clients/familia_tigre/, clients/pagina2/. Cada um com tom, paleta, restrições. Escala pra quando tiver mais clientes.

14. **AutoSkill watcher** — Analisa jobs rodados, detecta padrões, propõe nova skill. Isso é o skill creator autônomo da Fase 4.

15. **Skills responsivas a canal** — A MESMA skill (caption) recebe platform=instagram|tiktok e adapta. Menos código, mais reutilização.

16. **SLO por skill** — Latência alvo, max_cost, max_retries, fallback_skill. Se TTS premium demora demais, cai pra Kokoro básico automaticamente.

17. **Skills de meta-operação** — reuse_content, suggest_series, find_old_assets. Pegam histórico e sugerem ações. Monetização inteligente.

18. **Skill de batch jobs** — Manda lista de 20 temas, sistema cria todos de uma vez distribuindo por canais e datas.

19. **health-dashboard** — Status de serviços, fila de jobs, custo por dia. Já temos Metabase no Docker, só precisa conectar.

20. **Feature flags no Supabase** — Liga/desliga integrações arriscadas sem reiniciar o sistema.

### BOM MAS DEPOIS — Fase 4+ (15 ideias úteis mas não urgentes)

- Versionar skills como pacotes (@1.2.0) — bom pra quando tiver 50+ skills
- Skill Studio no Open WebUI — bom pra UX mas não é prioridade
- DSPy pra AB testing de prompts — poderoso mas complexo de integrar
- Skills multi-idioma com fallback — só quando expandir pra EN/ES
- Skill marketplace interno — só quando tiver múltiplos clientes
- Skill bootcamp_builder — meta demais pro momento
- Skill gerar_comentarios_estrategicos — risco de TOS do Instagram
- hardwarecheck.py como primeira skill — útil mas setup.sh já faz isso
- Separar products/ como diretórios — overengineering pro MVP
- Traefik como proxy reverso — só quando for acessar de fora
- CI/CD auto-update — só quando tiver staging/production separados
- Skill playlist_de_conteudo — agrupamento manual é ok por enquanto
- Skill serie_de_conteudo com arco narrativo — legal mas manual resolve
- Skill video_para_roteiro_regravado — nicho demais
- Celery como worker — Redis queue + worker simples basta

### EXCESSO — Cortar (descarte honesto)

- Monorepo com layout service + skills separado do que já foi feito — reescreveria tudo sem necessidade
- publisher-os-starter como repo template — é meta-projeto, não execução
- Dify substituindo LangGraph+CrewAI+n8n — mudança radical demais agora. Avaliar em Fase 4.
- Open Interpreter como executor — já temos Claude Code
- Cline/Continue/SWE-agent — redundantes com Claude Code + GSD agents

---

## VEREDITO DAS 40 SKILLS

As 40 skills do Perplexity são BEM definidas com JSON Schema. Mas tem redundância e priorização errada. Aqui minha reorganização:

### TIER 1 — Core (15 skills que o sistema PRECISA pra rodar)

| # | Skill | O que faz | Já existe no repo? |
|---|-------|-----------|---------------------|
| 1 | video_download | Baixa vídeo | ✅ Sim |
| 2 | transcriber | Transcreve com timestamps | ✅ Sim |
| 3 | highlight_extractor | Detecta melhores momentos via LLM | ⚠️ Parcial (script_writer.find_moments) |
| 4 | clip_cutter | Corta clipes nos timestamps | ✅ Sim (clipper.py) |
| 5 | subtitle_burner | Queima legenda animada | ⚠️ Parcial (subtitler.py básico) |
| 6 | tts_narrator | Voiceover local PT-BR | ✅ Sim (narrator.py) |
| 7 | carousel_generator | Carrossel completo | ✅ Sim (carousel.py) |
| 8 | hook_generator | Hooks otimizados | ✅ Sim (hook_generator.py) |
| 9 | caption_writer | Legendas por plataforma | ✅ Sim (caption_writer.py) |
| 10 | script_writer | Roteiros 30s/60s/10min | ✅ Sim (script_writer.py) |
| 11 | footage_finder | B-roll Pexels + yt-dlp | ✅ Sim (finder.py) |
| 12 | reel_assembler | Monta reel final | ⚠️ Parcial (composer.py) |
| 13 | publisher | Publica via Postiz | ✅ Sim (publisher.py) |
| 14 | repost_cataloger | Cataloga + viral score | ✅ Sim (cataloger.py + scorer.py) |
| 15 | content_adapter | Adapta por plataforma | ✅ Sim (adapter.py) |

### TIER 2 — Estratégia (10 skills que turbam a qualidade)

| # | Skill | O que faz | Existe? |
|---|-------|-----------|---------|
| 16 | ideia_multiformato | 1 tema → 10 ativos | ❌ CRIAR |
| 17 | trends_discovery | Tendências do nicho | ✅ Sim (discovery.py) |
| 18 | brief_campanha_30dias | Plano de conteúdo mensal | ❌ CRIAR |
| 19 | youtube_para_ecossistema | 1 vídeo → ecossistema completo | ❌ CRIAR (composta) |
| 20 | reaproveitamento_total | Qualquer ativo → múltiplos formatos | ❌ CRIAR (composta) |
| 21 | humanizer | Remove cara de IA do texto | ✅ Jarvis Installer |
| 22 | performance_recorder | Sincroniza métricas em Supabase | ❌ CRIAR |
| 23 | insights_performance | Por que funcionou / flopou | ❌ CRIAR |
| 24 | thumbnail_generator | Gera thumbnail estática | ⚠️ Parcial (image/) |
| 25 | calendario_editorial | Monta calendário consolidado | ❌ CRIAR |

### TIER 3 — Expansão (10 skills pra quando o core estiver rodando)

| # | Skill | O que faz |
|---|-------|-----------|
| 26 | scan_concorrentes | Analisa canais concorrentes |
| 27 | personas_audiencia | Define personas |
| 28 | pilares_conteudo | Sugere pilares editoriais |
| 29 | roadmap_growth | Plano tático 3 meses |
| 30 | vertical_auto_reframe | Smart crop 16:9→9:16 com face tracking |
| 31 | tts_premium | Voz premium com clonagem (Zonos) |
| 32 | repost_inteligente | Escolhe antigos pra repost |
| 33 | meme_generator | Memes automáticos |
| 34 | auto_skill_creator | Detecta padrões e propõe skills |
| 35 | ranking_skills | Ranqueia skills por impacto |

### TIER 4 — Nice to have (5 skills que podem esperar)

| # | Skill |
|---|-------|
| 36 | comentarios_estrategicos |
| 37 | titulo_youtube_viral |
| 38 | descricao_youtube_otimizada |
| 39 | broll_matcher (acervo próprio) |
| 40 | skill_cost_estimator |

---

## O QUE MUDA NO PUBLISHER OS (melhorias concretas)

### Adicionar ao mega-repo:

```
publisher-os/
├── core/
│   ├── policy_engine.py          # NOVO — decide modelo/skill/custo
│   ├── job_worker.py             # NOVO — worker Redis pra fila de jobs
│   ├── mcp_server.py             # NOVO — MCP server próprio do Publisher OS
│   └── ... (existente)
│
├── skills-registry.yaml           # NOVO — inventário central de skills
│
├── config/
│   ├── brands.yaml                # existe
│   ├── platforms.yaml             # existe
│   ├── models.yaml                # existe — MELHORAR com modos LOW/BALANCED/PREMIUM
│   ├── pipelines.yaml             # existe
│   ├── feature_flags.yaml         # NOVO
│   └── skill_slos.yaml            # NOVO — SLO por skill (latência, custo, retries)
│
├── clients/                       # NOVO — configs por negócio
│   ├── familia_tigre/
│   │   ├── editorial.yaml
│   │   ├── visual.yaml
│   │   └── restricoes.yaml
│   ├── pagina_2/
│   └── ...
│
├── skills/
│   ├── ... (16 existentes)
│   ├── strategy/                  # NOVO — skills de estratégia
│   │   ├── ideia_multiformato.py
│   │   ├── brief_campanha.py
│   │   ├── youtube_para_ecossistema.py
│   │   ├── reaproveitamento_total.py
│   │   └── calendario_editorial.py
│   ├── analytics/                 # NOVO — skills de métricas
│   │   ├── performance_recorder.py
│   │   ├── insights_performance.py
│   │   └── skill_ranking.py
│   └── meta/                      # NOVO — skills de evolução do sistema
│       ├── auto_skill_creator.py
│       └── healthcheck.py
```

### Melhorar no models.yaml:

```yaml
modes:
  LOW_COST:
    default_model: "local-fast"         # Qwen 7B
    fallback: "local-strong"            # Qwen 14B
    allow_cloud: false
    description: "Tudo local, custo zero"

  BALANCED:
    default_model: "local-strong"       # Qwen 14B
    fallback: "cloud-fast"              # Groq
    allow_cloud: true
    max_cloud_cost_per_job: 0.05        # R$0.05
    description: "Local primeiro, cloud quando precisa"

  PREMIUM:
    default_model: "cloud-strong"       # Claude Sonnet
    fallback: "cloud-fast"              # Groq
    allow_cloud: true
    description: "Máxima qualidade, custo maior"

active_mode: "BALANCED"
```

### Criar skills-registry.yaml:

```yaml
skills:
  - name: video_download
    module: skills.download.downloader
    class: Downloader
    tier: core
    lifecycle: production
    needs_gpu: false
    avg_cost: 0
    avg_latency_sec: 30
    fallback: null

  - name: transcriber
    module: skills.transcribe.transcriber
    class: Transcriber
    tier: core
    lifecycle: production
    needs_gpu: optional
    avg_cost: 0
    avg_latency_sec: 120
    fallback: "cloud_whisper"

  - name: hook_generator
    module: skills.content.hook_generator
    class: HookGenerator
    tier: core
    lifecycle: production
    needs_gpu: false
    avg_cost: 0
    avg_latency_sec: 5
    fallback: null
    slo:
      max_latency_sec: 15
      max_retries: 3

  - name: ideia_multiformato
    module: skills.strategy.ideia_multiformato
    class: IdeiaMultiformato
    tier: strategy
    lifecycle: experimental
    needs_gpu: false
    avg_cost: 0.02
    note: "Skill composta - chama hook, script, caption, carousel"

  # ... todas as 40
```

### Criar core/policy_engine.py (conceito):

```python
class PolicyEngine:
    """Decide qual modelo e skill usar baseado em modo, custo e hardware."""

    def __init__(self, config_path="config/models.yaml"):
        self.config = load_yaml(config_path)
        self.mode = self.config["active_mode"]

    def choose_model(self, task_type: str) -> str:
        """Escolhe modelo baseado no tipo de tarefa e modo ativo."""
        mode = self.config["modes"][self.mode]
        routing = self.config.get("routing_rules", {})

        if task_type in routing.get("easy", {}).get("tasks", []):
            return mode["default_model"]
        elif task_type in routing.get("hard", {}).get("tasks", []):
            if mode.get("allow_cloud"):
                return "cloud-strong"
            return mode.get("fallback", mode["default_model"])
        return mode["default_model"]

    def should_use_skill(self, skill_name: str, registry: dict) -> bool:
        """Verifica se skill está em production e disponível."""
        skill = registry.get(skill_name)
        if not skill:
            return False
        if skill["lifecycle"] != "production" and self.mode != "PREMIUM":
            return False
        return True
```

### Padronizar job_payload:

```python
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class JobPayload(BaseModel):
    type: str                           # "youtube_to_shorts", "carousel", "reel", "copy", "repost"
    topic: Optional[str] = None
    input_url: Optional[str] = None
    platforms: List[str] = ["instagram"]
    quality_mode: str = "BALANCED"       # LOW_COST, BALANCED, PREMIUM
    num_outputs: int = 1
    client_id: str = "familia_tigre"
    deadline: Optional[datetime] = None
    metadata: Optional[dict] = None
```

---

## O SISTEMA MELHORADO — VISÃO FINAL

### Antes (Publisher OS atual (gerado pela Manus)):
- 5 pipelines com lógica hardcoded
- Sem policy engine
- Sem registry de skills
- Sem modos de operação
- Jobs em memória em alguns lugares
- Templates/prompts parcialmente vazios
- 4 bugs impedindo execução

### Depois (Publisher OS v4 melhorado):
- 5 pipelines + 5 skills compostas de estratégia
- Policy engine decidindo modelo/custo dinamicamente
- Skills registry com lifecycle e SLOs
- 3 modos de operação (LOW/BALANCED/PREMIUM)
- Fila Redis com worker dedicado
- MCP server próprio (porta única pro ecossistema Claude)
- Configs por cliente (clients/)
- Feature flags pra ligar/desligar integrações
- Docker profiles cpu|gpu
- 40 skills definidas com JSON Schema (contrato de implementação pro Claude Code)
- Humanizer como step final em todo texto
- AutoSkill na Fase 4
- Feedback loop real (performance → insights → melhoria)

---

## ORDEM DE IMPLEMENTAÇÃO ATUALIZADA

### Fase 1 — Cirurgia + Fundação (2 dias)
1. Corrigir 4 bugs do publisher-os-final
2. Criar core/policy_engine.py
3. Criar skills-registry.yaml
4. Criar config/feature_flags.yaml
5. Padronizar JobPayload (Pydantic)
6. Docker --profile cpu|gpu
7. Subir docker-compose up --profile cpu

### Fase 2 — Validar 5 Pipelines (5 dias)
8. Testar Pipeline 1 com URL real
9. Testar Pipeline 2 com tema real
10. Testar Pipeline 3 com tema real
11. Testar Pipeline 4 com tema real
12. Testar Pipeline 5 com URL de reel

### Fase 3 — Skills de Estratégia + Integração (1 semana)
13. Criar ideia_multiformato
14. Criar youtube_para_ecossistema
15. Criar reaproveitamento_total
16. Criar brief_campanha_30dias
17. Criar calendario_editorial
18. Integrar Humanizer em todos os pipelines de texto
19. Conectar n8n-MCP
20. Conectar Postiz real
21. Conectar Langfuse real
22. Criar MCP server próprio do Publisher OS

### Fase 4 — Analytics + AutoSkill (contínuo)
23. Criar performance_recorder
24. Criar insights_performance
25. Criar auto_skill_creator (watcher)
26. Criar skill_ranking
27. Avaliar Zonos TTS vs Kokoro
28. Avaliar RouteLLM como camada sobre LiteLLM
29. Conectar Akasha → Pipeline de Reels
30. Escalar pra mais páginas/nichos/idiomas

---

## PROMPT ATUALIZADO PARA MANUS (o que ela deve fazer agora)

Com base em tudo que foi analisado, o Claude Code deve receber:

1. O publisher-os-final atual como base
2. As 4 correções cirúrgicas
3. Os novos arquivos: policy_engine.py, skills-registry.yaml, feature_flags.yaml, job_payload modelo Pydantic
4. As 40 skills com JSON Schema como CONTRATO de implementação
5. As 10 skills do Tier 2 (estratégia) para implementar
6. As 20 otimizações "ouro" como requisitos de arquitetura
7. Docker profiles cpu|gpu
8. Diretório clients/ com config da Família Tigre

---

## DIFERENCIAL vs VERSÃO ANTERIOR

| Aspecto | Antes | Depois |
|---------|-------|--------|
| Routing de modelos | Hardcoded por pipeline | Policy engine dinâmico |
| Registro de skills | Nenhum | skills-registry.yaml |
| Custo | Sem controle | 3 modos (LOW/BALANCED/PREMIUM) |
| Jobs | Memória Python parcial | Redis queue + Supabase |
| Interface unificada | Open WebUI só | MCP server próprio |
| Skills de estratégia | Zero | 5 compostas |
| Feedback loop | Langfuse existe mas não integrado | performance → insights → melhoria |
| Multi-cliente | brands.yaml genérico | clients/ com configs separadas |
| Governança | Nenhuma | Lifecycle + SLOs + feature flags |
| Padronização | Cada pipeline diferente | JobPayload Pydantic único |
