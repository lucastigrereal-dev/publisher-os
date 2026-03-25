# First Real Publish Checklist

## Pre-reqs

- `publish-worker` sobe com `docker compose --profile argos-worker up -d publish-worker`
- tabelas `social_accounts`, `posts` e `post_metrics` existem
- `JWT_SECRET` configurado no `.env`
- `MY_WHATSAPP_NUMBER` configurado no `.env` se quiser notificacoes
- token real do Instagram Graph API disponivel
- `ig_user_id` real disponivel
- uma `media_url` publica acessivel pelo Instagram disponivel

## Runtime checks

```bash
docker compose --profile argos-worker ps publish-worker
docker compose --profile argos-worker logs publish-worker --tail 100
docker compose exec redis redis-cli KEYS "bull:instagram-publish:*"
```

## First controlled flow

1. Inserir conta em `social_accounts`
2. Inserir `post` em status `scheduled` ou `draft`
3. Enfileirar job BullMQ pelo Python bridge
4. Observar logs do worker
5. Validar update de status no Postgres

## Safety rules

- usar primeiro uma conta de teste
- usar uma imagem publica simples
- testar um unico post
- nao automatizar volume antes do primeiro publish concluir
