# Skill: video_generation

**Camada:** 6 — Vídeo & Edição  
**Ferramenta Base:** `Stable Video Diffusion` / `AnimateAnyone`  
**Versão:** 2.0.0

## Descrição

Geração de vídeo a partir de imagens usando modelos de IA. Suporta Stable Video Diffusion (SVD) para animação de imagens estáticas e AnimateAnyone para animação de personagens humanos.

## Serviços Docker

| Serviço | Porta | Modelo |
|---------|-------|--------|
| `stable-video-diffusion` | 8501 | SVD-XT |
| `animate-anyone` | 8502 | Moore-AnimateAnyone |

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `generate_from_image` | Gera vídeo a partir de imagem (SVD) | `image_path: str`, `num_frames: int` |
| `animate_character` | Anima personagem (AnimateAnyone) | `image_path: str`, `pose_video: str` |

## Requisitos

- GPU NVIDIA com pelo menos 8GB VRAM
- Docker com suporte a GPU (`--gpus all`)
