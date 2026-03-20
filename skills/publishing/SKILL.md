# Skill: publishing

**Camada:** 8 — Publicação & Distribuição  
**Ferramenta Base:** `Postiz` (self-hosted) + APIs oficiais  
**Versão:** 2.0.0

## Descrição

Gerencia o agendamento e publicação de conteúdo em múltiplas plataformas. Utiliza o Postiz como publisher principal (suporta 14 plataformas) com fallback para APIs oficiais (Meta Graph, YouTube Data API v3, TikTok Content API).

## Plataformas Suportadas

| Plataforma | Via Postiz | Via API Direta |
|------------|-----------|----------------|
| Instagram | ✅ | ✅ Meta Graph API |
| TikTok | ✅ | ✅ TikTok Content API |
| YouTube | ✅ | ✅ YouTube Data API v3 |
| Threads | ✅ | ✅ Threads API |
| LinkedIn | ✅ | — |
| Pinterest | ✅ | — |
| X (Twitter) | ✅ | — |
| Reddit | ✅ | — |

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `publish` | Publica imediatamente | `media_path`, `caption`, `platform` |
| `schedule` | Agenda publicação | `media_path`, `caption`, `platform`, `scheduled_at` |
| `get_queue` | Retorna fila de publicação | — |
| `cancel_scheduled` | Cancela publicação agendada | `post_id: str` |

## Configuração

```env
POSTIZ_API_URL=http://localhost:3000
POSTIZ_API_KEY=your_postiz_api_key
```
