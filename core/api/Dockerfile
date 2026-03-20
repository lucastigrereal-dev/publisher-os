FROM python:3.11-slim

# Instalar dependências de sistema
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    git \
    curl \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Configurar diretório de trabalho
WORKDIR /app

# Instalar dependências Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install edge-tts psycopg2-binary pytrends --no-cache-dir && \
    pip install --no-cache-dir mem0ai dspy-ai langfuse crewai && \
    pip install --no-cache-dir python-statemachine && \
    pip install --no-cache-dir slowapi tenacity && \
    pip install --no-cache-dir pytest pytest-asyncio && \
    pip install --no-cache-dir langgraph langgraph-checkpoint-postgres && \
    pip install --no-cache-dir mcp && \
    pip install --no-cache-dir scikit-learn

# Copiar o restante do código
COPY . .

# Expor a porta da API (FastAPI)
EXPOSE 8000

# Comando para iniciar a aplicação
CMD ["uvicorn", "core.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
