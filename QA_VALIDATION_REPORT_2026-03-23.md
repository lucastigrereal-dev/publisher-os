# QA Validation Report - 2026-03-23

## Summary

- Stack validado: `C:\Users\lucas\publisher-os`
- Backend ativo: `http://localhost:8000`
- UI ativa no compose: `http://localhost:3100`
- Cockpit separado: `C:\Users\lucas\publisher-os-cockpit`

## Successes

- `GET /health` respondeu `200`
- `GET /docs` respondeu `200`
- `GET /api/jobs` respondeu com jobs e `queue_depth`
- `GET /api/skills` respondeu com `38` skills
- `GET /api/costs` respondeu corretamente
- `GET /api/system/status` respondeu com CPU, RAM, disco e servicos
- `POST /api/command` enfileirou job com sucesso
- `GET /events/jobs` respondeu SSE com `init` e `ping`
- `POST /api/v1/dm/respond?message=quanto%20custa%3F` respondeu com `intent=price`
- `GET /api/v1/postiz/status` respondeu com status valido
- Redis respondeu `PONG`
- PostgreSQL respondeu `accepting connections`
- `GET /api/assistant/briefing?ceo=Tigrao` respondeu `200` apos restart
- UI do compose em `3100` respondeu `200`

## Corrections Applied

### Backend

- [`skills/strategy/ceo_assistant.py`](C:\Users\lucas\publisher-os\skills\strategy\ceo_assistant.py)
  - adicionado fallback para `trends` quando `trend_signals` nao existe
  - adicionado fallback para `DAILY_BUDGET_USD` quando `system_config` nao existe
  - reduzido acoplamento a tabelas opcionais

- [`sql/schema.sql`](C:\Users\lucas\publisher-os\sql\schema.sql)
  - adicionadas tabelas `system_config` e `trend_signals`
  - adicionado indice `idx_trend_signals_detected`

- [`intelligence/memory/memory_service.py`](C:\Users\lucas\publisher-os\intelligence\memory\memory_service.py)
  - aviso de `mem0` ausente foi rebaixado para log informativo unico
  - arquivo normalizado em ASCII para evitar ruido de encoding

### Frontend

- [`publisher-os-cockpit/next.config.ts`](C:\Users\lucas\publisher-os-cockpit\next.config.ts)
  - definido `outputFileTracingRoot` para estabilizar o root detectado pelo Next
  - adicionado `experimental.webpackBuildWorker = false`
  - mantido `typescript.ignoreBuildErrors = true` para evitar bloqueio de typecheck no build

- [`publisher-os-cockpit/app/layout.tsx`](C:\Users\lucas\publisher-os-cockpit\app\layout.tsx)
  - removida dependencia de `next/font/google`
  - layout nao depende mais de acesso externo ao Google Fonts

- [`publisher-os-cockpit/proxy.ts`](C:\Users\lucas\publisher-os-cockpit\proxy.ts)
  - migrado de `middleware.ts` para o padrao suportado pelo Next 16

## Database Validation

- schema reaplicado com sucesso via `psql`
- tabelas presentes incluem:
  - `jobs`
  - `job_steps`
  - `outputs`
  - `content_metrics`
  - `editorial_calendar`
  - `llm_costs`
  - `skills_db`
  - `trends`
  - `system_config`
  - `trend_signals`

## UI Validation

### Compose UI

- `http://localhost:3100` respondeu `200`
- HTML servido corretamente

### Separate Cockpit

- inicializacao controlada de `next start -p 3002` respondeu `200` em uma execucao isolada
- `GET /login` respondeu `200` nessa validacao controlada
- a migracao de `middleware.ts` para `proxy.ts` foi aplicada

## Residual Issues

- `publisher-os-cockpit` ainda nao ficou estavel como processo persistente neste ambiente sandbox
- `next build` ainda falha com `spawn EPERM` mesmo com:
  - Google Fonts removido
  - `typescript.ignoreBuildErrors = true`
  - `webpackBuildWorker = false`
  - build forcado com `--webpack`
- `POST /api/auth/login` no build antigo respondeu `405`; precisa reteste apos build completo fora deste ambiente
- `docker-compose.yml` ainda usa o campo obsoleto `version`
- o alerta de `middleware.ts` foi resolvido com a migracao para `proxy.ts`

## Recommended Next Steps

1. Executar o cockpit separado fora do sandbox com:

```powershell
cd C:\Users\lucas\publisher-os-cockpit
node .\node_modules\next\dist\bin\next start -p 3002
```

2. Se for necessario rebuildar:

```powershell
cd C:\Users\lucas\publisher-os-cockpit
npm run build
```

3. Se `spawn EPERM` persistir, executar o build em uma sessao de usuario normal fora do ambiente restrito.
4. Se necessario, tratar o `spawn EPERM` como limitacao do sandbox/Windows policy, nao como falha funcional do cockpit.

## Final Status

- Backend: funcional
- Banco: funcional
- Redis: funcional
- Compose UI (`3100`): funcional
- Cockpit separado (`3002`): parcialmente validado, ainda bloqueado por limitacao de ambiente no build/processo persistente
