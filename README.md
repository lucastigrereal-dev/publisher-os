# Publisher OS — Sistema Operacional de Conteúdo com IA

> **Seu Jarvis pessoal de produção de conteúdo.** Um sistema completo, modular e automatizado para criar, editar e publicar conteúdo em múltiplas plataformas — do YouTube ao Instagram, do TikTok ao Threads.

---

## O que é o Publisher OS?

O Publisher OS é um mega-repositório que funciona como uma agência de conteúdo com 50 funcionários virtuais. Você fala:

- *"Cria 3 reels sobre Águas de São Pedro"*
- *"Transforma esse vídeo do YouTube em 5 shorts"*
- *"Cria um carrossel sobre 7 erros de hotéis no Instagram"*
- *"Reaproveita esse conteúdo em múltiplos formatos"*

E o sistema executa tudo automaticamente, ponta a ponta.

---

## Arquitetura em 8 Camadas

```
CAMADA 1 — INTERFACE / COMANDO
  Open WebUI (cockpit) + API FastAPI

CAMADA 2 — LLM GATEWAY / ROTEAMENTO
  LiteLLM Proxy → Ollama (local) → Groq → OpenAI → Anthropic

CAMADA 3 — ORQUESTRAÇÃO / AGENTES
  LangGraph (fluxos stateful) + n8n (workflows) + CrewAI (equipes)

CAMADA 4 — MEMÓRIA / BANCO
  Supabase/Postgres + Redis + Qdrant + Minio

CAMADA 5 — COLETA / SCRAPING
  yt-dlp + PyTrends + YouTube Data API

CAMADA 6 — VÍDEO / EDIÇÃO
  faster-whisper + FFmpeg + MoviePy + Kokoro TTS + Coqui-TTS + VoiceCraft

CAMADA 7 — GERAÇÃO DE CONTEÚDO / DESIGN
  LiteLLM/Instructor + html2image + Pillow + ComfyUI

CAMADA 8 — PUBLICAÇÃO / FEEDBACK LOOP
  Postiz + APIs oficiais + Langfuse + Metabase
```

---

## Início Rápido

```bash
# 1. Clonar e configurar
git clone https://github.com/seu-usuario/publisher-os.git
cd publisher-os
chmod +x setup.sh && ./setup.sh

# 2. Configurar variáveis de ambiente
cp .env.example .env
nano .env  # Preencher as chaves de API

# 3. Iniciar todos os serviços
docker-compose up -d

# 4. Acessar o cockpit
open http://localhost:3002  # Open WebUI
open http://localhost:5678  # n8n
open http://localhost:8000  # Publisher OS API
```

---

## Pipelines Disponíveis

| Pipeline | Entrada | Saída | Tempo Estimado |
|----------|---------|-------|----------------|
| YouTube → N Shorts | URL do YouTube | N vídeos verticais 9:16 | ~15 min |
| Tema → Carrossel | Tema/ideia | 10 slides PNG + legenda | ~5 min |
| Tema → Reels Originais | Tema + quantidade | N reels + copy multi-plataforma | ~30 min |
| Tema → Copy Multi-Plataforma | Tema | JSON com copy para todas as plataformas | ~3 min |
| Repost Engine | URL ou tema | Vídeo adaptado + agenda de publicação | ~10 min |
| Produção Completa | Tema | Vídeo + imagens + copy + publicação | ~60 min |

---

## Estrutura do Projeto

```
publisher-os/
├── core/               # Núcleo do sistema
│   ├── api/            # API FastAPI (porta 8000)
│   ├── gateway/        # LiteLLM config
│   └── orchestrator/   # Orquestrador + agentes + grafos LangGraph
├── skills/             # Módulos especializados (as "cabeças da Hidra")
├── workflows/          # Workflows JSON para n8n
├── prompts/            # Prompts dos agentes
├── templates/          # Templates HTML para carrosséis e thumbnails
├── config/             # Configurações (plataformas, modelos, pipelines)
├── storage/            # Inputs, outputs e assets
├── docs/               # Documentação completa
└── docker-compose.yml  # Infraestrutura completa
```

---

## Documentação

- [Arquitetura](docs/ARCHITECTURE.md) — Detalhamento das 8 camadas
- [Skills](docs/SKILLS.md) — Guia de todas as skills disponíveis
- [Pipelines](docs/PIPELINES.md) — Como os pipelines funcionam
- [Setup](docs/SETUP.md) — Guia completo de instalação
- [API](docs/API.md) — Referência da API REST

---

## Serviços e Portas

| Serviço | Porta | Descrição |
|---------|-------|-----------|
| Publisher OS API | 8000 | API principal |
| Open WebUI | 3002 | Cockpit de controle |
| n8n | 5678 | Orquestração de workflows |
| LiteLLM | 4000 | Gateway de LLMs |
| Ollama | 11434 | LLMs locais |
| Supabase Studio | 54321 | Interface do banco de dados |
| Langfuse | 3000 | Observabilidade de LLMs |
| Metabase | 3001 | Dashboards de performance |
| MinIO Console | 9001 | Storage de objetos |
| ComfyUI | 8188 | Geração de imagens IA |
| Qdrant | 6333 | Banco vetorial |

---

**Versão:** 2.0.0 | **Autor:** Manus AI | **Data:** Março 2026
