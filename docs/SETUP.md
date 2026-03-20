# Guia de Instalação e Configuração: Publisher OS

Este guia detalha os passos necessários para configurar o **Publisher OS** no seu ambiente local ou em nuvem.

## 📋 Pré-requisitos

Antes de iniciar, certifique-se de ter as seguintes ferramentas instaladas:

-   **Docker & Docker Compose:** Necessário para rodar os serviços isolados.
-   **Python 3.10+:** Para execução de scripts e sub-skills locais.
-   **FFmpeg:** Motor de processamento de vídeo (instale via `sudo apt install ffmpeg` ou equivalente).

## 🚀 Passo a Passo de Instalação

### 1. Clonar o Repositório e Preparar Ambiente

```bash
# Navegar até o diretório do projeto
cd publisher-os/

# Tornar o script de setup executável
chmod +x setup.sh

# Executar o setup inicial (cria .env, estrutura de pastas, etc.)
./setup.sh
```

### 2. Configurar Variáveis de Ambiente

Edite o arquivo `.env` que foi gerado pelo `setup.sh`:

```bash
nano .env
```

Preencha as chaves de API necessárias (OpenAI, Anthropic, etc.), as credenciais dos serviços (Supabase, Minio) e as URLs dos serviços que você pretende utilizar. **É crucial preencher todas as variáveis marcadas como `your_...`**.

### 3. Iniciar os Serviços Docker

```bash
docker-compose up -d
```

Isso iniciará os seguintes serviços:

-   **Open WebUI (Porta 3100):** Interface de usuário para interagir com LLMs e o sistema.
-   **Postiz (Porta 4200):** Plataforma de publicação multi-plataforma.
-   **LiteLLM (Porta 4000):** Gateway para LLMs.
-   **n8n (Porta 5678):** Orquestrador de workflows visuais.
-   **Redis (Porta 6379):** Cache e filas.
-   **Qdrant (Porta 6333):** Banco de dados vetorial.
-   **Minio (Porta 9000/9001):** Armazenamento de objetos.
-   **Ollama (Porta 11434):** Servidor de LLMs locais.
-   **Supabase DB (Porta 5432):** Banco de dados PostgreSQL.
-   **Supabase Studio (Porta 54321):** Interface web para o Supabase.
-   **Langfuse (Porta 3000):** Observabilidade e tracing de LLMs.
-   **Metabase (Porta 3001):** Business Intelligence e dashboards.
-   **ComfyUI (Porta 8188):** Geração de imagens IA (requer GPU).
-   **Stable Video Diffusion (Porta 8501):** Geração de vídeo a partir de imagem (requer GPU).
-   **AnimateAnyone (Porta 8502):** Animação de personagens (requer GPU).
-   **LLaVA (Porta 8503):** Compreensão multimodal (requer GPU).
-   **Open-Interpreter (Porta 8504):** Execução autônoma de código (requer GPU).
-   **Coqui-TTS (Porta 8505):** Geração de voz e clonagem (requer GPU).
-   **VoiceCraft (Porta 8506):** Edição e geração de fala com estilo (requer GPU).

### 4. Instalar Modelos Ollama (Opcional, mas Recomendado)

Para usar LLMs locais com Ollama, você precisará baixar os modelos. Acesse o container do Ollama e baixe os modelos desejados (ex: `llama2`, `mistral`).

```bash
docker exec -it ollama ollama pull llama2
docker exec -it ollama ollama pull mistral
# Ou qualquer outro modelo que você queira usar
```

### 5. Instalar Dependências Python (Local)

Se você for executar as sub-skills ou o orquestrador diretamente no seu ambiente Python local (fora do container `publisher-core`):

```bash
source venv/bin/activate # Ative seu ambiente virtual
pip install -r requirements.txt
```

## 🛠️ Testando a Instalação

Para verificar se o orquestrador principal está funcionando corretamente, você pode tentar executar uma missão de exemplo:

```bash
# Exemplo: Executar o pipeline YouTube para Shorts
python core/orchestrator/main.py --mission yt-to-shorts --url "https://www.youtube.com/watch?v=VIDEO_ID_AQUI" --num_shorts 3

# Exemplo: Gerar capítulos para um vídeo (requer arquivo de transcrição)
# python core/orchestrator/main.py --mission generate-chapters --video_path "caminho/para/video.mp4" --transcription_file "caminho/para/transcricao.json"

# Exemplo: Remover fundo de imagem
# python core/orchestrator/main.py --mission remove-bg --image_input "caminho/para/imagem.png" --image_output "caminho/para/imagem_sem_fundo.png"

# Exemplo: Gerar imagem com ComfyUI (certifique-se de que ComfyUI está rodando e acessível)
# python core/orchestrator/main.py --mission generate-image --llm_prompt "A futuristic city at sunset" --workflow_json "caminho/para/workflow.json" --image_output_name "my_futuristic_city"
```

## 📂 Estrutura de Armazenamento

-   **`storage/inputs/`:** Onde os vídeos baixados e outros inputs são armazenados.
-   **`storage/outputs/`:** Onde os clipes editados, roteiros, imagens finais e outros outputs são salvos.
-   **`storage/assets/`:** Logos, fontes, músicas e outros assets da sua marca.
-   **`jobs/`:** Logs e estados de jobs em execução.

## 🆘 Troubleshooting

-   **Erro de FFmpeg:** Certifique-se de que o FFmpeg está no seu PATH executando `ffmpeg -version`.
-   **Serviço Docker não inicia:** Verifique os logs do container com `docker-compose logs <nome_do_servico>`.
-   **Erro de LLM:** Verifique se o LiteLLM está rodando (porta 4000) e se suas chaves de API no `.env` estão corretas. Para Ollama, verifique se os modelos foram baixados.
-   **Problemas de Permissão:** Verifique se o usuário tem permissão de escrita nas pastas `storage/`, `jobs/` e `logs/`.

---
**Documentação gerada por:** Manus AI
**Data:** 16 de Março de 2026
