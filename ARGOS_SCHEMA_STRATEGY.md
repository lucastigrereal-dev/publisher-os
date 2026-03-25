# ARGOS Schema Strategy

## Goal

Integrar o schema necessario para o worker real do ARGOS sem quebrar o backend validado do `publisher-os`.

## Current Reality

O schema atual do `publisher-os` e centrado em:

- `jobs`
- `job_steps`
- `outputs`
- `content_metrics`
- `instagram_pages`
- `editorial_calendar`
- `llm_costs`

O worker ARGOS assume outro dominio principal:

- `social_accounts`
- `posts`
- `post_metrics`
- enums `post_status`, `post_format`, `account_platform`

## Main Collision

Hoje existem dois modelos de dominio concorrentes:

### Modelo atual do Publisher OS

- unidade principal: `job`
- artefato gerado: `output`
- metricas de publicacao/resultado: `content_metrics`
- contas/paginas: `instagram_pages`

### Modelo ARGOS

- unidade principal: `post`
- conta social: `social_accounts`
- metricas por post: `post_metrics`
- publicacao real orientada a Instagram Graph API

## Safe Decision

Nao substituir o schema atual no escuro.

Em vez disso, adotar uma estrategia de coexistencia controlada:

1. manter o schema atual como fonte da verdade operacional existente
2. adicionar o schema ARGOS como camada complementar de publicacao real
3. integrar por mapeamento progressivo entre `jobs/outputs` e `posts/social_accounts`
4. so depois decidir consolidacao total

## Recommended Migration Path

### Stage 1 - Additive Schema

Adicionar sem remover nada:

- enums `post_status`, `post_format`, `account_platform`
- tabela `social_accounts`
- tabela `posts`
- tabela `post_metrics`

Regra:

- nenhuma tabela atual deve ser alterada de forma destrutiva
- nenhum fluxo atual deve deixar de funcionar por causa do novo schema

### Stage 2 - Explicit Mapping Layer

Criar mapeamento entre dominios:

- `jobs` -> intencao/orquestracao
- `outputs` -> artefatos gerados
- `posts` -> unidade de publicacao real

Recomendacao:

- adicionar referencia de `job_id` em `posts`
- opcionalmente adicionar referencia de `output_id` em `posts`

Isso permite rastrear:

- qual job gerou o post
- qual output virou publicacao real

### Stage 3 - Controlled Worker Activation

So ativar o `publish-worker` para publicacao real quando existir pelo menos:

- `social_accounts` populada
- `posts` com dados minimos necessarios
- `JWT_SECRET` configurado
- tokens reais de Instagram disponiveis

### Stage 4 - Metrics Convergence

Decidir no futuro se:

- `content_metrics` continua como visao agregada do produto
ou
- `post_metrics` vira a fonte primaria

No curto prazo, manter ambos separados e documentados.

## What Not To Do

- nao substituir `sql/schema.sql` pelo `init.sql` do ARGOS
- nao remover `jobs`, `outputs`, `content_metrics` ou `instagram_pages`
- nao ligar o worker real assumindo que `posts/social_accounts` ja existem
- nao misturar migracao de schema com troca total de compose

## Recommended Next Step

Criar uma migracao incremental nova contendo apenas:

- enums ARGOS
- `social_accounts`
- `posts`
- `post_metrics`
- indices necessarios

Sem tocar nas tabelas existentes.

## Success Criteria

Esta fase estara correta quando:

- backend atual continuar funcional
- schema novo coexistir sem regressao
- worker real puder apontar para tabelas novas sem quebrar jobs antigos
- caminho de consolidacao futura ficar documentado

## Current Execution Status

Status em 2026-03-25:

- migracao aditiva aplicada com sucesso
- enums `post_status`, `post_format`, `account_platform` criados
- tabelas `social_accounts`, `posts`, `post_metrics` criadas
- tabelas antigas continuam coexistindo (`jobs`, `outputs`, `content_metrics`, `instagram_pages`)
- `pgvector` nao estava disponivel na imagem atual do Postgres, entao o draft foi aplicado sem coluna `embedding`

Implicacao pratica:

- o worker ARGOS ja tem o dominio minimo de tabelas para evoluir
- deduplicacao vetorial fica para uma fase posterior, junto com a estrategia de banco/imagem adequada
