# Skill: video

**Camada:** 6 — Vídeo & Edição  
**Ferramenta Base:** `FFmpeg` / `MoviePy`  
**Versão:** 2.0.0

## Descrição

Motor de edição programática de vídeo. Inclui corte, composição, adição de legendas, conversão de formato e criação de shorts. É o coração do processamento de vídeo do Publisher OS.

## Módulos

| Módulo | Arquivo | Função |
|--------|---------|--------|
| `Clipper` | `clipper.py` | Corta segmentos de vídeo por timestamps |
| `Subtitler` | `subtitler.py` | Queima legendas no vídeo (estilo TikTok) |
| `Composer` | `composer.py` | Compõe vídeo com áudio, footage e elementos |
| `ShortCreator` | `short_creator.py` | Pipeline completo de criação de shorts |

## Ações Disponíveis

### Clipper
| Ação | Parâmetros |
|------|------------|
| `clip` | `video_path`, `start_time`, `end_time`, `output_path` |
| `convert_to_vertical` | `video_path`, `output_path` |

### Subtitler
| Ação | Parâmetros |
|------|------------|
| `burn_subtitles` | `video_path`, `text`, `output_name` |
| `add_srt` | `video_path`, `srt_path`, `output_path` |

### Composer
| Ação | Parâmetros |
|------|------------|
| `compose` | `audio_path`, `footage_path`, `output_name` |
| `add_logo` | `video_path`, `logo_path`, `position` |

## Dependências

- `moviepy >= 1.0.3`
- `ffmpeg-python >= 0.2.0`
- `ffmpeg` (instalado no sistema)
