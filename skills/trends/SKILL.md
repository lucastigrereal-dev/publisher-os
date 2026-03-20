# Skill: trends

**Camada:** 5 — Coleta & Ingestão  
**Ferramenta Base:** `PyTrends` / `YouTube Data API`  
**Versão:** 2.0.0

## Descrição

Descobre tópicos em alta no Google Trends e no YouTube. Fornece dados de tendências para orientar a criação de conteúdo com maior potencial de alcance.

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `get_trending_topics` | Busca tendências para uma keyword | `keyword: str`, `geo: str` |
| `get_related_queries` | Retorna queries relacionadas | `keyword: str` |
| `get_interest_over_time` | Evolução do interesse ao longo do tempo | `keyword: str`, `timeframe: str` |
| `get_youtube_trending` | Vídeos em alta no YouTube | `region_code: str` |

## Exemplo de Uso

```python
from skills.trends.discovery import TrendsDiscovery

trends = TrendsDiscovery()
topics = trends.get_trending_topics("hotéis no Brasil", geo="BR")
print(topics)
```

## Dependências

- `pytrends >= 4.9.2`
- `requests >= 2.31.0`

## Configuração

```env
YOUTUBE_DATA_API_KEY=your_youtube_data_api_key
```
