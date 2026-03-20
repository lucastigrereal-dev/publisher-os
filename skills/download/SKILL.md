# Skill: download

**Camada:** 5 — Coleta & Ingestão  
**Ferramenta Base:** `yt-dlp`  
**Versão:** 2.0.0

## Descrição

Responsável por baixar vídeos, áudios e metadados de plataformas como YouTube, TikTok, Instagram e outras suportadas pelo `yt-dlp`. É a porta de entrada de mídia externa no Publisher OS.

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `download_video` | Baixa vídeo em alta qualidade | `url: str`, `output_dir: str` |
| `download_audio` | Extrai apenas o áudio | `url: str`, `output_dir: str` |
| `get_metadata` | Retorna metadados sem baixar | `url: str` |
| `download_playlist` | Baixa uma playlist completa | `url: str`, `max_items: int` |

## Exemplo de Uso

```python
from skills.download.downloader import Downloader

downloader = Downloader()
result = downloader.download_video("https://www.youtube.com/watch?v=VIDEO_ID")
print(result["file_path"])
```

## Dependências

- `yt-dlp >= 2023.11.16`
- `ffmpeg` (instalado no sistema)

## Configuração

```env
YT_DLP_COOKIES_PATH=storage/assets/cookies.txt
```
