
**De:** Arquiteto Principal  
**Para:** Manus AI — Executora de Construção  
**Data:** 16 de Março de 2026  

---

## CONTEXTO

Você recebeu pesquisas extensas com mais de 200 repositórios open source mapeados, analisados e categorizados para construir um sistema automatizado de produção de conteúdo com IA.

Esses repositórios cobrem: download de vídeo, transcrição, edição, geração de texto/roteiro/hook/legenda, criação de carrossel/thumbnail, publicação multi-plataforma, roteamento de LLM, orquestração de agentes, analytics e feedback loop.

Você também possui a Skill Factory — sua capacidade de criar skills sob demanda conforme detecta necessidades durante a construção. USE-A LIVREMENTE desde o início. Cada vez que você encontrar uma necessidade técnica repetida (clonar repo, analisar estrutura, extrair módulo, criar wrapper, validar integração), crie uma skill dedicada para isso. Isso é fundamental para a eficiência da construção.

---

## O QUE VOCÊ DEVE CONSTRUIR

Um mega-repositório unificado chamado `publisher-os/` que funcione como um sistema operacional de conteúdo.

O usuário final vai falar:

- "cria 3 reels sobre Águas de São Pedro"
- "transforma esse vídeo do YouTube em 5 shorts"  
- "cria um carrossel sobre 7 erros de hotéis no Instagram"
- "cria vídeo para YouTube + Shorts + Threads + legenda + thumbnail"
- "reaproveita esse conteúdo em múltiplos formatos"

E o sistema deve executar tudo automaticamente, ponta a ponta, como uma agência com 50 funcionários virtuais.

---

## ARQUITETURA DO SISTEMA (8 CAMADAS)

O sistema segue esta arquitetura em camadas. Respeite esta estrutura ao construir:

```
CAMADA 1 — INTERFACE / COMANDO
  Open WebUI (cockpit) + CLI customizado
  Usuário digita comando → sistema executa

CAMADA 2 — LLM GATEWAY / ROTEAMENTO  
  LiteLLM Proxy → Ollama (modelos locais)
  RouteLLM (decidir local vs pago)
  Fallback: Groq → OpenAI → Anthropic

CAMADA 3 — ORQUESTRAÇÃO / AGENTES
  LangGraph (fluxos stateful, human-in-loop)
  n8n (workflows visuais, webhooks, scheduling)
  CrewAI (equipes de sub-agentes especializados)

CAMADA 4 — MEMÓRIA / BANCO
  Supabase/Postgres (jobs, assets, histórico)
  Redis (filas, cache de respostas LLM)
  Qdrant (vector store para RAG editorial)
  Minio (storage de vídeos, imagens, áudios)

CAMADA 5 — COLETA / SCRAPING
  yt-dlp (download universal)
  PyTrends (Google Trends)
  YouTube Data API (trending oficial)

CAMADA 6 — VÍDEO / EDIÇÃO
  faster-whisper (transcrição local)
  FFmpeg + MoviePy/ReelPy (edição programática)
  ShortGPT / YT_to_Shorts (pipeline de shorts)
  Kokoro TTS (voiceover local)

CAMADA 7 — GERAÇÃO DE CONTEÚDO / DESIGN
  Outlines + Instructor (scripts estruturados)
  html2image + Pillow (thumbnails e carrosséis)
  ComfyUI API (artes com Stable Diffusion)

CAMADA 8 — PUBLICAÇÃO / FEEDBACK LOOP
  Postiz (multi-plataforma: IG, TikTok, YT)
  YouTube + TikTok APIs oficiais
  Langfuse (observabilidade de LLMs)
  Metabase (dashboards de performance)
```

---

## ESTRUTURA DE PASTAS DO MEGA-REPO

Gere o repositório com esta estrutura:

```
publisher-os/
├── docker-compose.yml
├── .env.example
├── README.md
├── setup.sh
│
├── core/
│   ├── gateway/
│   │   ├── config.yaml
│   │   └── Dockerfile
│   ├── orchestrator/
│   │   ├── agents/
│   │   │   ├── researcher.py
│   │   │   ├── scriptwriter.py
│   │   │   ├── editor.py
│   │   │   ├── designer.py
│   │   │   ├── publisher.py
│   │   │   ├── analyst.py
│   │   │   └── adapter.py
│   │   ├── graphs/
│   │   │   ├── youtube_to_shorts.py
│   │   │   ├── carousel_flow.py
│   │   │   ├── copy_flow.py
│   │   │   ├── reel_from_scratch.py      # fluxo Tema → Reels originais
│   │   │   ├── repost_flow.py           # fluxo Repost engine
│   │   │   ├── full_production.py
│   │   │   └── repurpose_flow.py
│   │   └── main.py
│   └── api/
│       ├── main.py
│       ├── routes/
│       │   ├── jobs.py
│       │   ├── skills.py
│       │   └── health.py
│       └── Dockerfile
│
├── skills/
│   ├── download/
│   │   ├── SKILL.md
│   │   ├── downloader.py
│   │   ├── config.py
│   │   └── tests/
│   │       └── test_downloader.py
│   ├── transcribe/
│   │   ├── SKILL.md
│   │   ├── transcriber.py
│   │   └── tests/
│   │       └── test_transcriber.py
│   ├── video/
│   │   ├── SKILL.md
│   │   ├── clipper.py
│   │   ├── subtitler.py
│   │   ├── composer.py
│   │   ├── converter.py
│   │   └── tests/
│   ├── tts/
│   │   ├── SKILL.md
│   │   ├── narrator.py
│   │   └── tests/
│   ├── image/
│   │   ├── SKILL.md
│   │   ├── thumbnail.py
│   │   ├── carousel.py
│   │   └── tests/
│   ├── content/
│   │   ├── SKILL.md
│   │   ├── hook_generator.py
│   │   ├── script_writer.py
│   │   ├── cta_generator.py
│   │   ├── caption_writer.py
│   │   ├── adapter.py
│   │   └── tests/
│   ├── trends/
│   │   ├── SKILL.md
│   │   ├── discovery.py
│   │   └── tests/
│   ├── footage/                # busca vídeos de fundo / B-roll
│   │   ├── SKILL.md
│   │   ├── finder.py           # Pexels API + stock + yt-dlp fallback
│   │   └── tests/
│   ├── repost/                 # repost engine
│   │   ├── SKILL.md
│   │   ├── cataloger.py        # analisa e cataloga reels no Supabase
│   │   ├── adapter.py          # adapta legenda, CTA, formato por página
│   │   ├── scorer.py           # viral score + decisão de repost
│   │   └── tests/
│   └── publishing/
│       ├── SKILL.md
│       ├── publisher.py
│       ├── scheduler.py
│       └── tests/
│
├── workflows/
│   ├── youtube_to_shorts.json
│   ├── create_carousel.json
│   ├── create_reel.json
│   ├── create_reel_original.json   # pipeline de reels do zero
│   ├── create_copy_multiplatform.json
│   ├── full_production.json
│   └── repurpose_content.json
│
├── prompts/
│   ├── hooks/
│   │   ├── hook_viagem.txt
│   │   ├── hook_curiosidade.txt
│   │   └── hook_polemica.txt
│   ├── scripts/
│   │   ├── script_reel_30s.txt
│   │   ├── script_youtube_10min.txt
│   │   └── script_shorts_60s.txt
│   ├── captions/
│   │   ├── caption_instagram.txt
│   │   ├── caption_threads.txt
│   │   └── caption_tiktok.txt
│   └── system/
│       ├── researcher_persona.txt
│       ├── scriptwriter_persona.txt
│       └── editor_persona.txt
│
├── templates/
│   ├── carousel/
│   │   ├── template_clean.html
│   │   ├── template_bold.html
│   │   └── styles.css
│   └── thumbnail/
│       ├── template_yt.html
│       └── template_reel.html
│
├── storage/
│   ├── inputs/
│   ├── outputs/
│   │   ├── videos/
│   │   ├── images/
│   │   ├── audio/
│   │   └── text/
│   └── assets/
│       ├── logos/
│       ├── fonts/
│       └── music/
│
├── jobs/
│   ├── pending/
│   ├── processing/
│   └── done/
│
├── logs/
│   ├── llm_calls/
│   └── job_history/
│
├── config/
│   ├── platforms.yaml
│   ├── brands.yaml
│   ├── models.yaml
│   └── pipelines.yaml
│
└── docs/
    ├── ARCHITECTURE.md
    ├── SKILLS.md
    ├── PIPELINES.md
    ├── SETUP.md
    └── API.md
```

---

## REPOS PRIORITÁRIOS PARA INTEGRAR

### NÚCLEO (obrigatório)

| Repo | Link | Função no sistema |
|------|------|-------------------|
| Ollama | github.com/ollama/ollama | LLM local |
| LiteLLM | github.com/BerriAI/litellm | Gateway/proxy LLMs |
| n8n | github.com/n8n-io/n8n | Orquestração workflows |
| Supabase | github.com/supabase/supabase | Banco + storage + filas |
| Open WebUI | github.com/open-webui/open-webui | Interface/cockpit |
| Redis | github.com/redis/redis | Cache + filas |

### VÍDEO / EDIÇÃO (obrigatório)

| Repo | Link | Função no sistema |
|------|------|-------------------|
| yt-dlp | github.com/yt-dlp/yt-dlp | Download de vídeos |
| faster-whisper | github.com/SYSTRAN/faster-whisper | Transcrição local |
| FFmpeg | ffmpeg.org | Motor de edição |
| MoviePy | github.com/Zulko/moviepy | API Python edição |
| ShortGPT | github.com/RayVentura/ShortGPT | Pipeline de shorts |
| YT_to_Shorts | github.com/ArkounM/YT_to_Shorts | YouTube → Shorts |
| auto-subtitle | github.com/m1guelpf/auto-subtitle | Legendas automáticas |
| Kokoro TTS | github.com/hexgrad/kokoro | Voiceover local |
| ReelPy | github.com/aipengineer/ReelPy | Edição FFmpeg pythônica |

### GERAÇÃO DE TEXTO / COPY (obrigatório)

| Repo | Link | Função no sistema |
|------|------|-------------------|
| Instructor | github.com/jxnl/instructor | Output estruturado LLM |
| Outlines | github.com/dottxt-ai/outlines | Geração estruturada |
| DSPy | github.com/stanfordnlp/dspy | Otimização de prompts |
| CrewAI | github.com/crewAIInc/crewAI | Multi-agentes |
| LangGraph | github.com/langchain-ai/langgraph | Fluxos stateful |

### DESIGN / CARROSSEL / THUMBNAIL (obrigatório)

| Repo | Link | Função no sistema |
|------|------|-------------------|
| html2image | github.com/vgalin/html2image | HTML → PNG carrosséis |
| Pillow | github.com/python-pillow/Pillow | Manipulação imagem |
| ComfyUI | github.com/comfyanonymous/ComfyUI | Geração imagens IA |
| rembg | github.com/danielgatis/rembg | Remoção de fundo |

### PUBLICAÇÃO (obrigatório)

| Repo | Link | Função no sistema |
|------|------|-------------------|
| Postiz | github.com/gitroomhq/postiz-app | Publicação multi-plataforma |

### ANALYTICS / ROUTING (obrigatório)

| Repo | Link | Função no sistema |
|------|------|-------------------|
| Langfuse | github.com/langfuse/langfuse | Observabilidade LLMs |
| RouteLLM | github.com/lm-sys/RouteLLM | Routing custo/qualidade |
| Portkey Gateway | github.com/Portkey-AI/gateway | AI Gateway fallback |
| Promptfoo | github.com/promptfoo/promptfoo | Testing A/B prompts |
| PyTrends | github.com/GeneralMills/pytrends | Google Trends API |

### OPCIONAIS (integrar se maduro)

| Repo | Link | Função |
|------|------|--------|
| Minio | github.com/minio/minio | Object storage local |
| Qdrant | github.com/qdrant/qdrant | Vector store RAG |
| Metabase | github.com/metabase/metabase | Dashboards BI |
| LocalAI | github.com/mudler/LocalAI | Drop-in OpenAI |
| Remotion | github.com/remotion-dev/remotion | Vídeos em React |
| Trafilatura | github.com/adbar/trafilatura | Extração texto sites |

---

## OS 5 PIPELINES QUE DEVEM FUNCIONAR

### Pipeline 1 — YouTube → 5 Shorts

```
INPUT: URL de vídeo do YouTube
  → yt-dlp baixa vídeo + áudio
  → faster-whisper transcreve com timestamps
  → LLM (via LiteLLM → Ollama) detecta 5 melhores momentos
  → FFmpeg corta cada clipe nos timestamps
  → FFmpeg converte para 9:16 (vertical)
  → auto-subtitle queima legendas
  → Pillow/MoviePy adiciona logo + CTA final
  → Outputs em storage/outputs/videos/
  → Job registrado no Supabase
  → n8n notifica que job está pronto
OUTPUT: 5 vídeos verticais prontos
```

### Pipeline 2 — Tema → Carrossel Instagram

```
INPUT: tema (ex: "7 erros de hotéis no Instagram")
  → LLM gera estrutura JSON via Instructor (10 slides)
  → LLM gera hook de abertura (slide 1)
  → LLM gera CTA de fechamento (slide 10)
  → Jinja2 renderiza template HTML por slide
  → html2image converte para PNG
  → Pillow compõe com paleta da marca
  → LLM gera legenda + hashtags
  → Outputs em storage/outputs/images/
  → Job registrado no Supabase
OUTPUT: 10 PNGs + legenda.txt + hashtags.txt
```

### Pipeline 3 — Tema → Copy Multi-Plataforma

```
INPUT: tema (ex: "dicas de viagem para Campos do Jordão")
  → LLM pesquisa ângulos (agente researcher)
  → LLM gera roteiro base (agente scriptwriter)
  → LLM deriva:
      • hook (3 variações)
      • legenda Instagram
      • post Threads
      • descrição YouTube com SEO
      • CTA por plataforma
      • título YouTube
      • thumbnail brief
  → JSON estruturado via Instructor
  → Salvo em storage/outputs/text/
  → Job registrado no Supabase
OUTPUT: JSON com copy para todas as plataformas
```

### Pipeline 4 — Tema → Reels originais (do zero)

```
INPUT: tema + quantidade (ex: "cria 3 reels sobre Águas de São Pedro")
  → LLM pesquisa ângulos e referências (agente researcher)
  → LLM gera roteiro de 30-60s para cada reel (agente scriptwriter)
  → LLM gera hook de abertura (3 variações por reel)
  → CAMINHO PARALELO A — Áudio:
      → Kokoro TTS gera voiceover do roteiro
  → CAMINHO PARALELO B — Visual:
      → Footage finder busca vídeos de fundo (Pexels API / stock / yt-dlp)
      → LLM gera prompts de B-roll se necessário
  → FFmpeg + MoviePy monta vídeo: voz + footage + cortes
  → auto-subtitle queima legendas animadas estilo TikTok
  → FFmpeg mixa trilha sonora de fundo (volume baixo)
  → Pillow/MoviePy adiciona logo + CTA + intro
  → Render final 9:16 vertical
  → LLM deriva automaticamente:
      • legenda Instagram com emojis
      • hashtags relevantes
      • post adaptado para Threads
      • versão adaptada para TikTok (sem logo)
      • thumbnail/capa brief
  → Outputs em storage/outputs/videos/ e storage/outputs/text/
  → Job registrado no Supabase com status e metadata
  → n8n notifica que job está pronto para aprovação
OUTPUT: 3 reels prontos (9:16) + legenda + hashtags + post Threads + versão TikTok + thumbnail brief
```

### Pipeline 5 — Repost engine (baixar, catalogar, adaptar, repostar)

```
INPUT: URL de reel/vídeo OU comando "busca reels sobre [tema]"
  → yt-dlp baixa o vídeo original
  → LLM analisa: nicho, tema, viral score, qualidade
  → Catalogador registra no Supabase:
      • URL original
      • fonte/criador
      • tags de nicho
      • viral score estimado
      • data de coleta
  → LLM decide se vale repostar (score mínimo)
  → Adapter gera:
      • nova legenda adaptada para cada página
      • hashtags relevantes
      • CTA novo
  → FFmpeg adapta:
      • adiciona intro/logo da página
      • remove marca d'água original (se possível)
      • ajusta formato se necessário
  → Scheduler decide:
      • qual das 6 páginas tem mais afinidade com o tema
      • qual horário postar
      • se posta em cascata (1 página por vez) ou simultâneo
  → Job registrado no Supabase com link para original
  → n8n coloca na fila de publicação
OUTPUT: vídeo adaptado + legenda + hashtags + agenda de publicação por página
```

---

## COCKPIT DE CONTROLE — DASHBOARD CENTRAL

O sistema DEVE ter um painel de controle central com os seguintes módulos:

### Módulo 1 — Comando
- Interface Open WebUI como cockpit principal
- Usuário digita jobs em linguagem natural
- Jobs disparam via webhook para n8n
- Histórico de comandos

### Módulo 2 — Jobs em tempo real
- Lista de jobs: pendente / processando / pronto / falhou
- Status de cada pipeline em execução
- Logs de cada step
- Tempo de execução por job

### Módulo 3 — Métricas por plataforma
- Dashboard Metabase conectado ao Supabase
- Alcance, saves, shares, follows por post
- Melhor horário de publicação por plataforma
- Melhor formato (reel vs carrossel vs post)
- Performance por página (qual das 6 performa mais)

### Módulo 4 — Custos e performance IA
- Langfuse monitorando cada chamada LLM
- Custo por job
- Tokens consumidos por pipeline
- Latência por modelo
- Qual modelo foi usado em cada step
- Alerta se custo por post ultrapassar R$0,50

### Módulo 5 — Fila de aprovação
- Preview do conteúdo antes de publicar
- Botões: aprovar / rejeitar / editar
- Modo automático (posta direto) ou manual (espera aprovação)
- Notificação quando job precisa de aprovação

### Módulo 6 — Calendário editorial
- Agenda de publicação por página
- Visualização semanal/mensal
- Slots de horário por plataforma
- Drag-and-drop para reagendar

---

## SISTEMA DE PUBLICAÇÃO

O sistema de publicação deve funcionar assim:

### Publisher principal: Postiz (self-hosted)
- github.com/gitroomhq/postiz-app
- Suporta 14 plataformas: Instagram, TikTok, YouTube, Threads, LinkedIn, Pinterest, X, Reddit, Discord, Slack, Bluesky, Mastodon, Facebook
- Self-hosted via Docker (custo zero)
- API para integração com n8n

### Fallback seguro: APIs oficiais diretas
- Meta Graph API (Instagram oficial — sem risco de ban)
- YouTube Data API v3 (upload + scheduling)
- TikTok Content API (upload oficial)
- Threads API

### Orquestração: n8n como cérebro de publicação
- Decide qual plataforma recebe qual conteúdo
- Rotação entre as 6 páginas de Instagram
- Regra: página com mais afinidade com tema publica primeiro
- Cascata: se performar bem na primeira página, replica nas outras
- Scheduler: melhor horário por plataforma e audiência

### Modos de operação
- **Automático:** job aprovado → publica no próximo slot disponível
- **Manual:** job pronto → entra na fila de ap
(Content truncated due to size limit. Use line ranges to read remaining content)