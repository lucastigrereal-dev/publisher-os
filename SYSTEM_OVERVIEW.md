# ARGOS System Overview

## Overview

Hoje o sistema esta dividido em 2 repositorios principais:

- backend/orquestracao: `publisher-os`
- frontend cockpit separado: `publisher-os-cockpit`

O `publisher-os` e a fonte da verdade operacional: API FastAPI, fila, banco, Redis, gateway LLM, n8n e integracoes. O `publisher-os-cockpit` e um cliente Next.js separado, pensado para consumir o backend em `http://localhost:8000`.

Estado alvo: o produto final se chama `ARGOS` e deve convergir para um sistema unico. Enquanto a unificacao nao acontece, o `publisher-os` continua sendo a base de convergencia e a fonte da verdade.

Documentos relacionados:

- `ARGOS_TARGET_ARCHITECTURE.md`
- `ARGOS_UNIFICATION_PLAN.md`
- `ARGOS_SCHEMA_STRATEGY.md`
- `ARGOS_EXECUTION_STATUS.md`

## Backend Architecture

O desenho funcional do backend esta descrito em `README.md` e materializado em `docker-compose.yml`.

Camadas principais:

- interface/comando: FastAPI + Open WebUI
- gateway LLM: LiteLLM
- orquestracao: n8n + agentes/skills
- estado/dados: Redis + Supabase/Postgres + Qdrant
- geracao/publicacao: pipelines de conteudo, Postiz e modulos de midia

Servicos validados:

- `publisher-core` em `8000`
- `open-webui` em `3100`
- `redis` host `6382`
- `supabase-db` host `5434`
- `litellm` host `4002`
- `n8n` em `5678`

## Current State

- backend: funcional
- banco: funcional
- redis: funcional
- OpenAPI/docs: funcional
- UI do compose em `3100`: funcional
- cockpit separado em `3002`: parcialmente validado, ainda bloqueado neste sandbox por `spawn EPERM`

Relatorio operacional: `QA_VALIDATION_REPORT_2026-03-23.md`

## What Was Validated

Backend:

- `GET /health`
- `GET /docs`
- `GET /api/jobs`
- `GET /api/skills`
- `GET /api/costs`
- `GET /api/system/status`
- `POST /api/command`
- `GET /events/jobs` via SSE
- `POST /api/v1/dm/respond`
- `GET /api/v1/postiz/status`
- `GET /api/assistant/briefing`

Runtime/infra:

- Redis respondeu `PONG`
- PostgreSQL respondeu `accepting connections`
- schema base existe
- fila e chaves `publisher:*` existem no Redis

## Practical Rules For New Devs Or Agents

- trate `publisher-os` como fonte da verdade operacional
- trate `publisher-os-cockpit` como frontend temporariamente separado e em futura incorporacao ao ARGOS unificado
- use `http://localhost:8000/openapi.json` como contrato vivo da API
- confira `sql/schema.sql` antes de mexer em consultas ou modelagem
- para debug de dados, olhe Redis + Postgres antes da UI

## Entry Points

Backend:

- `README.md`
- `docker-compose.yml`
- `sql/schema.sql`
- `core/`

Cockpit:

- `app/`
- `next.config.ts`
- `proxy.ts`
- `lib/api.ts`

## Startup Flow

Backend:

```bash
cd C:\Users\lucas\publisher-os
docker compose up -d
```

Validacao:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/docs
curl http://localhost:8000/api/jobs
curl http://localhost:8000/api/skills
```

UI disponivel hoje:

- `http://localhost:3100`

Cockpit separado:

```bash
cd C:\Users\lucas\publisher-os-cockpit
npm run build
node .\node_modules\next\dist\bin\next start -p 3002
```

## Open Issues

1. `docker-compose.yml` ainda usa `version`
2. `publisher-os-cockpit` ainda nao teve validacao final fora do sandbox
3. o build do cockpit sofre `spawn EPERM` neste ambiente
4. o README do cockpit estava generico e precisava refletir o projeto real
5. nome e porta oficial da UI ainda precisam padronizacao

## Recommended Evolution

Curto prazo:

- mergear primeiro o PR do backend
- validar o cockpit fora do sandbox
- corrigir README do cockpit
- padronizar a porta oficial da UI
- ativar modulos ARGOS de baixo risco diretamente no backend base

Medio prazo:

- decidir qual interface sera absorvida pelo ARGOS final
- remover duplicidade de interface
- criar script unico de bootstrap
- transformar o QA report em checklist automatizado
- integrar worker real de publicacao sem quebrar o compose validado

Longo prazo:

- documentar contrato backend <-> cockpit enquanto a unificacao nao termina
- fixar estrategia de auth
- adicionar migracoes formais de banco
- separar modulos experimentais dos obrigatorios
- consolidar tudo sob um repositorio/produto final chamado `ARGOS`

## Target State

ARGOS deve terminar como um unico sistema com:

- backend, worker e scheduler no mesmo nucleo operacional
- frontend oficial unico
- auth e contratos consistentes
- bootstrap e observabilidade centralizados
- zero ambiguidade sobre porta, UI oficial e fonte da verdade
