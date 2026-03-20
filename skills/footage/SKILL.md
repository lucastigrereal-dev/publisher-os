# Skill: footage

**Camada:** 5 — Coleta & Ingestão  
**Ferramenta Base:** `Pexels API` / `yt-dlp` (fallback)  
**Versão:** 2.0.0

## Descrição

Busca e baixa vídeos de fundo (B-roll) para composição de reels e vídeos faceless. Prioriza a Pexels API para vídeos stock gratuitos e usa `yt-dlp` como fallback para outras fontes.

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `find_footage` | Busca vídeos por prompts visuais | `visual_prompts: list[str]` |
| `search_pexels` | Busca diretamente na Pexels | `query: str`, `count: int` |
| `download_footage` | Baixa um vídeo específico | `url: str`, `output_dir: str` |

## Configuração

```env
PEXELS_API_KEY=your_pexels_api_key
```
