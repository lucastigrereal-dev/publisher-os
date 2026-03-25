# ARGOS Master Roadmap

## Goal

Levar `publisher-os` + `publisher-os-cockpit` ate o estado final de um unico sistema chamado `ARGOS`.

## Status Legend

- `done`
- `in_progress`
- `planned`
- `blocked_by_real_credentials`

## Block 1 - Core Backend Stabilization

- scheduler, bridge, auth, limiter, cost tracker - `done`
- worker profile opcional no compose - `done`
- runtime do worker - `done`

## Block 2 - ARGOS Domain Schema

- schema aditivo `social_accounts/posts/post_metrics` - `done`
- estrategia de coexistencia documentada - `done`
- pgvector real no banco atual - `planned`

## Block 3 - Worker Integration

- worker Node integrado ao repo - `done`
- enqueue real via BullMQ - `done`
- primeiro ciclo controlado com token fake - `done`
- primeiro publish real - `blocked_by_real_credentials`

## Block 4 - Frontend Convergence

- cockpit como frontend oficial do ARGOS - `done`
- plano e gap map do frontend - `done`
- publish queue ligada ao dominio ARGOS - `done`
- social accounts UI - `done`
- posts UI - `done`
- approval queue UI - `done`
- analytics inicial ligado ao dominio ARGOS - `done`

## Block 5 - Product Flow Completion

- briefing -> jobs -> approval -> queue -> worker - `in_progress`
- metrics sync real automatizado - `planned`
- learning loop inicial no dominio novo - `done`
- learning loop real completo no dominio novo - `in_progress`

## Block 6 - Runtime Governance

- delivery check, prod ready, incident mode - `done`
- PR gate, regression check, test plan - `done`
- bootstrap unico - `in_progress`
- QA automatizado - `in_progress`

## Block 7 - Documentation

- system overview - `done`
- target architecture - `done`
- schema strategy - `done`
- unification plan - `done`
- frontend click test - `done`
- master roadmap - `done`

## Block 8 - Unification Endgame

- decidir UI oficial final sem duplicidade - `in_progress`
- consolidar naming/branding final ARGOS - `in_progress`
- consolidar bootstrap/runtime/porta oficial - `planned`
- consolidar repositorios em um sistema unico - `planned`

## Next Executable Steps

1. bootstrap unico do ARGOS
2. checklist automatizado de QA
3. primeira publicacao real com credenciais verdadeiras
4. metrics sync real
5. learning loop real
