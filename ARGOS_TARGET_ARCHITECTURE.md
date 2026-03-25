# ARGOS Target Architecture

## Goal

Convergir `publisher-os` e `publisher-os-cockpit` para um unico sistema chamado `ARGOS`, cobrindo o ciclo completo:

- briefing
- geracao de conteudo
- quality gates
- aprovacao
- agendamento
- publicacao real
- metricas
- learning loop

## Layers

### Layer 1 - Interface

- Cockpit web
- Open WebUI
- n8n

Objetivo final:

- uma interface oficial unica do ARGOS
- interfaces auxiliares apenas quando agregarem valor real

### Layer 2 - Backend / Orchestration

- FastAPI
- rotas `/api/*`
- SSE para jobs e eventos
- jobs, skills, custos, status de sistema
- CrewAI / LangGraph / skills
- LiteLLM gateway
- Redis / Postgres / Qdrant

### Layer 3 - Real Publishing Worker

- Node.js + BullMQ
- JWT compartilhado com o backend
- rate limiting por conta
- publicacao real via Instagram Graph API
- notificacoes operacionais

### Layer 4 - Data

Dominio atual coexistente:

- `jobs`
- `outputs`
- `content_metrics`
- `instagram_pages`

Dominio ARGOS aditivo:

- `social_accounts`
- `posts`
- `post_metrics`

## End-to-End Flow

### 1. Briefing e Ideacao

- usuario pede um conteudo
- backend recebe o comando
- strategist/assistant consulta trends, memoria e referencias
- o sistema produz um briefing operacional

### 2. Geracao

- research
- script/caption
- design/media
- edicao/ajuste final

### 3. Quality Gates

- score de qualidade/marca
- verificacao de repeticao de conteudo
- review humano quando necessario

### 4. Approval e Scheduling

- o conteudo e aprovado
- entra em fila de agendamento
- vira unidade de publicacao real

### 5. Queue e Worker

- Python enfileira via bridge BullMQ
- worker consome no Redis
- worker resolve auth, limites e conta social

### 6. Publicacao Real

- cria container
- poll de status
- publica no Instagram
- atualiza estado no banco

### 7. Feedback Operacional

- notificacao
- SSE para frontend
- atualizacao de dashboard e status de job

### 8. Metrics Sync

- coleta de metricas apos janela minima
- persistencia em `post_metrics`
- consolidacao no dominio analitico do produto

### 9. Learning Loop

- identifica posts acima do threshold
- extrai padroes
- alimenta memoria/learning
- melhora a proxima geracao

## Rules For Implementation

- nao quebrar o backend validado
- nao substituir compose inteiro no escuro
- nao substituir schema inteiro no escuro
- ativar modulos novos por coexistencia
- consolidar apenas quando houver contrato e validacao real

## What Counts As Done

O alvo arquitetural so estara realmente atingido quando:

- existir uma unica narrativa de produto chamada `ARGOS`
- a publicacao real estiver validada ponta a ponta
- o dominio de dados estiver consolidado ou claramente mapeado
- a UI oficial estiver decidida
- o loop de metricas e aprendizado estiver funcional
