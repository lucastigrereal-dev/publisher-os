# Guia de Skills: Publisher OS (A Hidra de Missões)

Este documento detalha o funcionamento das **Skills** ("cabeças da Hidra") do **Publisher OS**, explicando como elas são criadas, organizadas e utilizadas.

## 🏗️ O Conceito de Skill

No **Publisher OS**, uma **Skill** é um módulo autônomo e especializado que resolve uma tarefa específica dentro da cadeia de produção de conteúdo. Cada skill segue uma anatomia padronizada:

```text
skills/nome-da-skill/
├── SKILL.md        # Documentação mestre e metadados
├── scripts/        # Motores principais (Python/Shell)
├── references/     # Documentação técnica e guias
├── templates/      # Modelos de entrada/saída
└── tests/          # Testes automatizados
```

## 🛠️ Skills Atuais (Fase 2 - Jarvis Edition)

| Skill | Camada | Função Principal | Ferramenta Base |
| :--- | :--- | :--- | :--- |
| **`download`** | 5 | Coleta de assets de vídeo/áudio | `yt-dlp` |
| **`transcribe`** | 6 | Transcrição de áudio para texto | `faster-whisper` |
| **`video`** | 6 | Edição programática e cortes | `FFmpeg` / `MoviePy` |
| **`subtitler`** | 6 | Adição de legendas (queimadas ou em arquivo) | `FFmpeg` / `MoviePy` |
| **`clipper`** | 6 | Corte e conversão de segmentos de vídeo | `MoviePy` / `FFmpeg` |
| **`composer`** | 6 | Composição de vídeo com elementos | `MoviePy` |
| **`short_form_video`** | 6 | Criação automatizada de vídeos curtos (Shorts) | `yt-dlp` / `faster-whisper` / `MoviePy` / `ShortGPT` |
| **`content`** | 7 | Geração de roteiros, ganchos e sumarização | `LiteLLM` / `Ollama` / `YT_to_Shorts` |
| **`chapter_generator`** | 7 | Geração de marcadores de capítulo para YouTube | `LiteLLM` / `YT_to_Shorts` |
| **`image`** | 7 | Criação de carrosséis e thumbnails | `html2image` / `Pillow` |
| **`comfyui_generator`** | 7 | Geração de imagens artísticas via Stable Diffusion | `ComfyUI API` |
| **`background_remover`** | 7 | Remoção de fundo de imagens | `Rembg` |
| **`instructor_parser`** | 2 | Extração de dados estruturados de LLMs | `Instructor` |
| **`outlines_parser`** | 2 | Geração de texto estruturado com gramáticas | `Outlines` |
| **`langgraph_orchestrator`** | 3 | Orquestração de workflows de agentes estatais | `LangGraph` |
| **`crewai_orchestrator`** | 3 | Orquestração de equipes de agentes colaborativos | `CrewAI` |
| **`trends`** | 5 | Descoberta de tópicos em alta | `PyTrends` |
| **`publishing`** | 8 | Agendamento e publicação | `Postiz` |
| **`video_generation`** | 6 | Geração de vídeo a partir de imagem e animação de personagens | `Stable Video Diffusion` / `AnimateAnyone` |
| **`multimodal_ai`** | 2, 3 | Compreensão multimodal e execução autônoma de código | `LLaVA` / `Open-Interpreter` |
| **`tts`** | 6 | Narração de texto para áudio | `Kokoro TTS` |
| **`coqui_tts`** | 6 | Geração de voz de alta qualidade e clonagem de voz | `Coqui-TTS` |
| **`voicecraft`** | 6 | Edição de fala zero-shot e TTS com controle de estilo | `VoiceCraft` |

## 🏭 Criando Novas Skills (A Skill Factory)

Novas skills podem ser criadas sob demanda utilizando a **Skill Factory** do Manus. Basta fornecer uma missão e o sistema gerará a estrutura base automaticamente.

### Exemplo de Comando para Criar Skill:
*"Manus, use a Skill Factory para criar uma skill de 'seo-analyzer' que busque palavras-chave no Google e sugira melhorias para títulos do YouTube."*

## 🔄 Orquestração de Skills

As skills não trabalham sozinhas. Elas são coordenadas pelo **Orchestrator** (`core/orchestrator/main.py`), que define a sequência de execução e a passagem de dados entre elas. O orquestrador agora suporta a definição de **Pipelines** complexos usando `LangGraph` e a coordenação de **Equipes de Agentes** usando `CrewAI`.

### Fluxo de Exemplo (Pipeline YouTube para Shorts):
1. `download` (vídeo) → 2. `transcribe` (áudio) → 3. `content` (encontrar momentos) → 4. `short-form-video` (criar shorts) → 5. `publishing` (publicar)

---
**Documentação gerada por:** Manus AI
**Versão:** 2.0.0
