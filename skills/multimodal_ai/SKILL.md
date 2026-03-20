# Skill: multimodal_ai

**Camada:** 2 & 3 — Inteligência & Orquestração  
**Ferramenta Base:** `LLaVA` / `Open-Interpreter`  
**Versão:** 2.0.0

## Descrição

Skill transversal que adiciona capacidades multimodais ao Publisher OS. LLaVA permite compreender imagens e vídeos; Open-Interpreter permite executar código autonomamente para resolver tarefas complexas.

## Serviços Docker

| Serviço | Porta | Função |
|---------|-------|--------|
| `llava` | 8503 | Compreensão visual (imagens, frames de vídeo) |
| `open-interpreter` | 8504 | Execução autônoma de código |

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `analyze_image` | Analisa uma imagem com LLaVA | `image_path: str`, `prompt: str` |
| `analyze_video_frame` | Analisa um frame de vídeo | `video_path: str`, `timestamp: float` |
| `execute_code` | Executa código via Open-Interpreter | `task: str` |

## Casos de Uso

- Analisar frames de vídeo para identificar momentos de engajamento
- Analisar carrosséis de concorrentes para extrair padrões visuais
- Executar scripts de scraping ou análise de dados autonomamente
