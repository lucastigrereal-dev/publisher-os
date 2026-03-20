# Skill: repost

**Camada:** 8 — Publicação & Distribuição  
**Ferramenta Base:** `yt-dlp` / `LiteLLM` / `Supabase`  
**Versão:** 2.0.0

## Descrição

Motor de repost inteligente. Baixa, analisa, cataloga e adapta conteúdo viral para repostagem nas páginas gerenciadas. Inclui scoring de viralidade, adaptação de legenda e agendamento inteligente.

## Módulos

| Módulo | Arquivo | Função |
|--------|---------|--------|
| `Cataloger` | `cataloger.py` | Cataloga reels no Supabase |
| `Adapter` | `adapter.py` | Adapta legenda e CTA por página |
| `Scorer` | `scorer.py` | Calcula viral score e decide repost |

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `catalog` | Cataloga um reel no Supabase | `url: str` |
| `score` | Calcula viral score | `video_path: str` |
| `adapt` | Adapta conteúdo para repost | `analysis: dict`, `target_page: str` |
| `schedule_repost` | Agenda repost nas páginas | `adapted_content: dict` |

## Critérios de Viral Score

O score mínimo para repost é **0.6** (em escala 0–1). Os critérios incluem:
- Qualidade do vídeo (resolução, duração)
- Engajamento estimado (likes/views ratio)
- Relevância do nicho
- Originalidade do conteúdo
