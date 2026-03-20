# Guia de Pipelines: Publisher OS

Este documento detalha os **Pipelines** ("missões") do **Publisher OS**, explicando as sequências de execução de skills para atingir objetivos de produção de conteúdo.

## 🎬 Pipeline 1: YouTube → N Shorts (Orquestrado por LangGraph)

Este pipeline automatiza a criação de clipes verticais curtos a partir de um vídeo longo do YouTube, utilizando a orquestração robusta do LangGraph.

### Sequência de Execução (Nós do LangGraph):

1.  **`download_video`:** Baixa o vídeo original em alta qualidade usando a skill `downloader`.
2.  **`transcribe_video`:** Gera a transcrição com timestamps detalhados usando a skill `transcriber`.
3.  **`find_interesting_moments`:** Identifica os N melhores momentos (hooks) baseados na transcrição e lógica de LLM, usando a skill `script_writer`.
4.  **`create_shorts`:** Cria os clipes de vídeo curtos, aplicando cortes, legendas e outros aprimoramentos, utilizando a skill `short_form_video`.
    *   **Sub-passos dentro de `create_shorts` (skills envolvidas):**
        *   `clipper`: Corta os segmentos de vídeo.
        *   `subtitler`: Adiciona legendas (queimadas).
        *   `composer`: Combina elementos visuais e sonoros.
        *   `comfyui_generator` (futuro): Gera thumbnails ou elementos gráficos para os shorts.
5.  **`END`:** O pipeline finaliza, e os shorts gerados estão prontos para a próxima etapa (publicação).

### Exemplo de Uso:

```bash
python core/orchestrator/main.py --mission yt-to-shorts --url "https://www.youtube.com/watch?v=VIDEO_ID_AQUI" --num_shorts 3
```

## 📸 Pipeline 2: Ideia → Carrossel Viral

Este pipeline transforma uma ideia ou tema em um carrossel visual pronto para o Instagram.

### Sequência de Execução:
1.  **`trends`:** Valida o tema e sugere palavras-chave em alta.
2.  **`content`:** Gera os textos para cada slide (título, conteúdo, CTA).
3.  **`image`:** Aplica os textos em templates HTML/CSS e gera as imagens PNG.
4.  **`content`:** Escreve a legenda otimizada com hashtags.
5.  **`publishing`:** Agenda o carrossel no Instagram e Threads.

## 🎙️ Pipeline 3: Texto → Vídeo Narrado (Faceless)

Este pipeline cria vídeos de narração (estilo "faceless channel") a partir de um roteiro de texto.

### Sequência de Execução:
1.  **`content`:** Gera o roteiro completo e sugestões de cenas/estoque.
2.  **`tts`:** Converte o roteiro em uma narração natural.
    *   **Alternativa:** `coqui_tts` ou `voicecraft` podem ser usados para narrações com clonagem de voz ou controle de estilo, se o roteiro exigir.
3.  **`download`:** Baixa vídeos/imagens de estoque baseados nas sugestões.
4.  **`video`:** Compõe a narração com as imagens de estoque e trilha sonora.
5.  **`video_generation`:** Gera o vídeo final a partir dos elementos compostos, utilizando modelos avançados como Stable Video Diffusion ou AnimateAnyone (se aplicável).
6.  **`video`:** Adiciona legendas dinâmicas.
7.  **`publishing`:** Publica o vídeo finalizado.

## 🧠 Aplicação da Skill Multimodal AI

A skill `multimodal_ai` é transversal e pode ser integrada em diversas etapas dos pipelines existentes para aprimorar a inteligência e a capacidade de análise dos agentes. Por exemplo:

-   **No Pipeline 1 (`YouTube → N Shorts`):** Utilizar `multimodal_ai` para analisar visualmente os frames do vídeo e identificar momentos de maior engajamento ou para compreender o contexto visual de um trecho de áudio.
-   **No Pipeline 2 (`Ideia → Carrossel Viral`):** Empregar `multimodal_ai` para analisar imagens de carrosséis de sucesso e extrair padrões visuais ou para gerar sugestões de design baseadas em prompts textuais e referências visuais.
-   **No Pipeline 3 (`Texto → Vídeo Narrado`):** Usar `multimodal_ai` para selecionar automaticamente as melhores imagens de estoque que correspondam ao tom e ao conteúdo da narração, ou para animar elementos visuais de forma inteligente.
-   **Na Camada 2 (Inteligência & Tomada de Decisão):** A `multimodal_ai` pode ser usada para enriquecer a pesquisa, permitindo que os agentes compreendam artigos com imagens, gráficos e vídeos, e até mesmo executem código para extrair dados de páginas web complexas.

## 🔄 Pipeline 4: Repurposing Multi-Plataforma

Este pipeline pega um conteúdo de sucesso e o adapta para todas as outras redes.

### Sequência de Execução:
1.  **`content`:** Analisa o conteúdo original (ex: post do blog ou vídeo).
2.  **`content`:** Cria variantes (Threads, LinkedIn Post, TikTok Script, IG Caption).
3.  **`image`:** Gera artes específicas para cada variante.
4.  **`publishing`:** Distribui o conteúdo em todas as redes agendadas.

---
**Documentação gerada por:** Manus AI
**Versão:** 2.0.0
