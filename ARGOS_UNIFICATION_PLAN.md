# ARGOS Unification Plan

## Goal

Transformar `publisher-os` + `publisher-os-cockpit` em um unico sistema final chamado `ARGOS`.

## Current Truth

- `publisher-os` e a base operacional valida hoje
- `publisher-os-cockpit` ainda esta em estabilizacao
- a unificacao deve preservar o backend funcional antes de absorver a UI separada

## Phases

### Phase 1 - Stabilize Core

- manter `publisher-os` como fonte da verdade
- integrar modulos ARGOS de baixo risco
- evitar substituicao cega de compose e schema

### Phase 2 - Real Publishing Layer

- integrar `publish-worker`
- adicionar bridge BullMQ
- ligar rate limiting e auth compartilhada
- manter fallback de publishing atual enquanto estabiliza
- ativar worker por `docker compose --profile argos-worker up -d publish-worker`
- so promover como padrao depois de validar schema, tokens e fluxo real de publicacao

### Phase 3 - Data and Contracts

- revisar schema atual vs schema ARGOS
- decidir migracoes incrementais
- formalizar contratos backend <-> UI

### Phase 4 - UI Convergence

- validar `publisher-os-cockpit` fora do sandbox
- decidir o frontend oficial do ARGOS
- absorver ou descartar duplicidade com Open WebUI

### Phase 5 - Product Unification

- documentacao unica
- bootstrap unico
- runbooks unificados
- naming e branding finais sob `ARGOS`

## Rules

- backend validado nao pode regredir
- schema nao deve ser substituido no escuro
- worker real entra por coexistencia, nao por troca abrupta
- cockpit so entra no nucleo apos validacao real fora do sandbox
