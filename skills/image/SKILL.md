# Skill: image

**Camada:** 7 — Geração de Conteúdo & Design  
**Ferramenta Base:** `html2image` / `Pillow` / `Rembg`  
**Versão:** 2.0.0

## Descrição

Criação de imagens para redes sociais: carrosséis, thumbnails e artes. Renderiza templates HTML/CSS como PNG via `html2image`, manipula imagens com `Pillow` e remove fundos com `rembg`.

## Módulos

| Módulo | Arquivo | Função |
|--------|---------|--------|
| `CarouselCreator` | `carousel.py` | Cria carrosséis de imagens para Instagram |
| `BackgroundRemover` | `remover.py` | Remove fundo de imagens via Rembg |

## Ações Disponíveis

### CarouselCreator
| Ação | Parâmetros |
|------|------------|
| `create_carousel` | `content: list[dict]` |
| `create_platform_asset` | `variant: dict`, `platform: str` |
| `render_slide` | `slide_data: dict`, `template: str` |

### BackgroundRemover
| Ação | Parâmetros |
|------|------------|
| `remove_background` | `input_path: str`, `output_path: str` |

## Templates Disponíveis

- `templates/carousel/template_clean.html` — Layout minimalista
- `templates/carousel/template_bold.html` — Layout impactante
- `templates/thumbnail/template_yt.html` — Thumbnail YouTube
- `templates/thumbnail/template_reel.html` — Capa de Reel

## Dependências

- `html2image >= 1.1.0`
- `Pillow >= 10.1.0`
- `rembg[cpu] >= 2.0.0`
