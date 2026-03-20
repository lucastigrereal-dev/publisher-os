# API Reference: Publisher OS

Este documento detalha as interfaces de programação (APIs) disponíveis para interagir com o **Publisher OS**, tanto via Python quanto via REST (em breve).

## 🚀 Core API (Python)

O orquestrador central é a principal interface para executar missões complexas e gerenciar pipelines.

### `PublisherOrchestrator`
Localizado em `core/orchestrator/main.py`.

#### `run_youtube_to_shorts(youtube_url, num_shorts=5, language="pt")`
Executa o pipeline completo de transformar um vídeo longo do YouTube em múltiplos clipes curtos (Shorts).
-   **`youtube_url` (str):** Link do vídeo do YouTube.
-   **`num_shorts` (int):** Quantidade de shorts desejada.
-   **`language` (str):** Idioma para transcrição (ex: "pt", "en").
-   **Retorno:** `Dict[str, Any]` com status, lista de shorts gerados (caminhos dos arquivos, conteúdo), mensagens de log e erros.

#### `generate_youtube_chapters(transcription_segments, video_duration, min_chapters=5, max_chapters=15)`
Gera marcadores de capítulo para um vídeo do YouTube a partir de segmentos de transcrição.
-   **`transcription_segments` (List[Dict[str, Any]]):** Segmentos de transcrição com timestamps.
-   **`video_duration` (int):** Duração total do vídeo em segundos.
-   **`min_chapters` (int):** Número mínimo de capítulos a gerar.
-   **`max_chapters` (int):** Número máximo de capítulos a gerar.
-   **Retorno:** `Dict[str, Any]` com status e texto dos capítulos gerados.

#### `remove_background_from_image(input_image_path, output_image_path=None, model="u2net")`
Remove o fundo de uma imagem usando a skill `BackgroundRemover`.
-   **`input_image_path` (str):** Caminho para a imagem de entrada.
-   **`output_image_path` (str, opcional):** Caminho para salvar a imagem de saída. Se `None`, salva no mesmo diretório com sufixo `_no_bg`.
-   **`model` (str):** Modelo a ser usado para remoção de fundo (ex: "u2net", "u2netp").
-   **Retorno:** `Dict[str, Any]` com status e caminho do arquivo de saída.

#### `parse_llm_output_with_instructor(text_input, pydantic_model, system_prompt=None, user_prompt_template="{text_input}", max_retries=3)`
Extrai dados estruturados de um texto usando um modelo Pydantic e a skill `InstructorParser`.
-   **`text_input` (str):** Texto a ser parseado.
-   **`pydantic_model` (Type[BaseModel]):** Classe Pydantic para definir a estrutura de saída.
-   **`system_prompt` (str, opcional):** Prompt de sistema para o LLM.
-   **`user_prompt_template` (str, opcional):** Template do prompt do usuário.
-   **`max_retries` (int):** Número máximo de tentativas em caso de falha no parsing.
-   **Retorno:** `Dict[str, Any]` com status e o objeto Pydantic parseado.

#### `generate_structured_text_with_outlines(prompt, grammar_type, grammar, model_instance=None)`
Gera texto estruturado com LLM usando a skill `OutlinesParser`.
-   **`prompt` (str):** Prompt para o LLM.
-   **`grammar_type` (str):** Tipo de gramática ("json" ou "regex").
-   **`grammar` (str):** A gramática (JSON Schema ou Regex string).
-   **`model_instance` (Any, opcional):** Instância do modelo LLM (ex: `outlines.models.openai("gpt-4o-mini")`).
-   **Retorno:** `Dict[str, Any]` com status e o texto estruturado gerado.

#### `run_langgraph_workflow(compiled_graph, initial_state)`
Executa um workflow LangGraph compilado usando a skill `LangGraphOrchestrator`.
-   **`compiled_graph` (Any):** O grafo LangGraph compilado.
-   **`initial_state` (Dict[str, Any]):** Estado inicial do workflow.
-   **Retorno:** `Dict[str, Any]` com o estado final do workflow.

#### `create_langgraph_workflow(nodes, edges, entry_point, state_class)`
Cria um workflow LangGraph compilado a partir de nós e arestas.
-   **`nodes` (dict):** Dicionário de nós do grafo.
-   **`edges` (list):** Lista de tuplas representando as arestas.
-   **`entry_point` (str):** Nome do nó de entrada.
-   **`state_class` (Type[LangGraphAgentState]):** Classe de estado para o grafo.
-   **Retorno:** `Any` (o grafo LangGraph compilado).

#### `run_crewai_mission(agents, tasks, process)`
Executa uma missão de equipe usando a skill `CrewAIOrchestrator`.
-   **`agents` (List[Agent]):** Lista de agentes CrewAI.
-   **`tasks` (List[Task]):** Lista de tarefas CrewAI.
-   **`process` (Process):** Tipo de processo (sequential, hierarchical).
-   **Retorno:** `Dict[str, Any]` com status e o resultado da execução da crew.

#### `create_crewai_agent(role, goal, backstory, tools=None, verbose=True, allow_delegation=False)`
Cria um agente CrewAI.
-   **`role` (str):** Papel do agente.
-   **`goal` (str):** Objetivo do agente.
-   **`backstory` (str):** Histórico do agente.
-   **`tools` (List[Any], opcional):** Ferramentas que o agente pode usar.
-   **`verbose` (bool):** Se deve imprimir logs detalhados.
-   **`allow_delegation` (bool):** Se o agente pode delegar tarefas.
-   **Retorno:** `Agent` (objeto CrewAI Agent).

#### `create_crewai_task(description, agent, expected_output=None)`
Cria uma tarefa CrewAI.
-   **`description` (str):** Descrição da tarefa.
-   **`agent` (Agent):** Agente responsável pela tarefa.
-   **`expected_output` (str, opcional):** Descrição do output esperado.
-   **Retorno:** `Task` (objeto CrewAI Task).

#### `generate_image_with_comfyui(prompt, workflow_json_path=None, output_filename="generated_image.png", **kwargs)`
Gera uma imagem usando o ComfyUI a partir de um prompt e um workflow JSON.
-   **`prompt` (str):** Prompt textual para a geração da imagem.
-   **`workflow_json_path` (str, opcional):** Caminho para um arquivo JSON de workflow do ComfyUI. Se `None`, usa um workflow padrão.
-   **`output_filename` (str, opcional):** Nome do arquivo de saída da imagem.
-   **`**kwargs`:** Argumentos adicionais para o gerador do ComfyUI.
-   **Retorno:** `Dict[str, Any]` com status e caminho do arquivo de saída.

## 🧠 Sub-Skills API

Cada sub-skill ("cabeça da Hidra") possui sua própria API especializada.

### `Downloader` (Camada 5)
Localizado em `skills/download/downloader.py`.
-   `download_video(url)`: Baixa vídeo na melhor qualidade.
-   `download_audio(url)`: Baixa apenas o áudio (MP3).
-   `get_metadata(url)`: Extrai metadados sem baixar.

### `Transcriber` (Camada 6)
Localizado em `skills/transcribe/transcriber.py`.
-   `transcribe_audio(audio_path, language="en", model_size="base", compute_type="int8")`: Transcreve áudio com timestamps.
-   `save_as_json(result, output_path)`: Salva transcrição em JSON.

### `Clipper` (Camada 6)
Localizado em `skills/video/clipper.py`.
-   `cut_segment(input_path, start_time, end_time, output_path)`: Corta um trecho do vídeo.
-   `convert_to_vertical(input_path, output_path)`: Converte vídeo para 9:16.

### `Subtitler` (Camada 6)
Localizado em `skills/video/subtitler.py`.
-   `add_subtitles_to_video(video_path, transcription_segments, output_path, font_size=24, font_color='white', bg_color='black')`: Adiciona legendas queimadas ao vídeo.

### `Composer` (Camada 6)
Localizado em `skills/video/composer.py`.
-   `compose_video(elements, output_path)`: Combina elementos de vídeo, áudio e texto para criar novas composições.

### `ShortCreator` (Camada 6)
Localizado em `skills/short-form-video/short_creator.py`.
-   `create_short_from_moment(video_path, start_time, end_time, text_content, output_filename)`: Cria um short a partir de um segmento de vídeo e texto.

### `ScriptWriter` (Camada 7)
Localizado em `skills/content/script_writer.py`.
-   `generate_reel_script(transcription)`: Cria roteiro para vídeos curtos.
-   `generate_caption(script, platform)`: Cria legenda para redes sociais.
-   `find_interesting_moments(transcription_segments, num_moments)`: Identifica momentos de destaque em uma transcrição.

### `ChapterGenerator` (Camada 7)
Localizado em `skills/chapter-generator/chapter_generator.py`.
-   `generate_chapters(transcription_segments, video_duration, min_chapters=5, max_chapters=15)`: Gera marcadores de capítulo para um vídeo.

### `CarouselCreator` (Camada 7)
Localizado em `skills/image/carousel.py`.
-   `generate_carousel(mission_name, topics)`: Cria carrossel de imagens.

### `TrendsDiscovery` (Camada 5)
Localizado em `skills/trends/discovery.py`.
-   `get_trending_topics()`: Busca termos em alta no Google Trends.
-   `get_related_queries(keyword)`: Busca termos relacionados.

### `Publisher` (Camada 8)
Localizado em `skills/publishing/publisher.py`.
-   `schedule_post(content_path, caption, platforms, scheduled_at)`: Agenda posts via Postiz.
-   `get_post_metrics(post_id)`: Coleta métricas de performance.

### `Narrator` (Camada 6)
Localizado em `skills/tts/narrator.py`.
-   `generate_speech(text, output_path, voice='default')`: Converte texto em áudio.

## 🌐 REST API (Planejado)

O servidor FastAPI em `core/api/main.py` fornecerá endpoints para interagir com o Publisher OS via HTTP. Exemplos de endpoints planejados:

-   `POST /jobs/yt-to-shorts`: Inicia a missão de YouTube para Shorts.
-   `GET /jobs/{job_id}`: Verifica o status de um job em execução.
-   `GET /skills`: Lista todas as skills ativas e suas descrições.
-   `POST /skills/{skill_name}/run`: Executa uma skill específica.

---
**Documentação gerada por:** Manus AI
**Versão:** 2.0.0
