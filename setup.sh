#!/bin/bash

# Publisher OS — Script de Setup Automatizado
# Versão: 2.0.0 | Autor: Manus AI

set -e

echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║          Publisher OS — Setup Automatizado v2.0          ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# 1. Verificar dependências básicas
echo "🔍 Verificando dependências..."
command -v docker >/dev/null 2>&1 || { echo >&2 "❌ Docker não encontrado. Instale o Docker primeiro: https://docs.docker.com/get-docker/"; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo >&2 "❌ Docker Compose não encontrado. Instale o Docker Compose primeiro."; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo >&2 "❌ Python 3 não encontrado. Instale o Python 3.10+."; exit 1; }
echo "✅ Dependências básicas OK"

# 2. Criar arquivo .env a partir do exemplo
if [ ! -f ".env" ]; then
    echo ""
    echo "🔑 Criando arquivo .env a partir do .env.example..."
    cp .env.example .env
    echo "⚠️  IMPORTANTE: Edite o arquivo .env com suas chaves de API antes de continuar."
    echo "    Execute: nano .env"
fi

# 3. Criar ambiente virtual Python
if [ ! -d "venv" ]; then
    echo ""
    echo "🐍 Criando ambiente virtual Python..."
    python3 -m venv venv
fi

# 4. Instalar dependências Python
echo ""
echo "📦 Instalando dependências Python..."
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q 2>/dev/null || echo "⚠️  Algumas dependências podem ter falhado. Verifique o requirements.txt."
echo "✅ Dependências Python instaladas"

# 5. Criar estrutura de diretórios
echo ""
echo "📂 Criando estrutura de diretórios..."
mkdir -p storage/{inputs,outputs/{videos,images,audio,text},assets/{logos,fonts,music}}
mkdir -p jobs/{pending,processing,done}
mkdir -p logs/{llm_calls,job_history}
mkdir -p skills/{download,transcribe,video,tts,image,content,trends,footage,repost,publishing,video_generation,multimodal_ai,coqui_tts,voicecraft,pipeline_builder}
echo "✅ Estrutura de diretórios criada"

# 6. Criar arquivos .gitkeep para manter pastas vazias no git
find storage jobs logs -type d -empty -exec touch {}/.gitkeep \;

# 7. Criar .gitignore se não existir
if [ ! -f ".gitignore" ]; then
    cat > .gitignore << 'EOF'
# Ambiente Python
venv/
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
*.egg-info/

# Variáveis de ambiente
.env

# Storage (arquivos de mídia)
storage/inputs/*
storage/outputs/*
!storage/inputs/.gitkeep
!storage/outputs/.gitkeep

# Jobs e logs
jobs/pending/*
jobs/processing/*
jobs/done/*
logs/llm_calls/*
logs/job_history/*

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
EOF
    echo "✅ .gitignore criado"
fi

echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║                  Setup Concluído! ✅                     ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""
echo "📋 Próximos passos:"
echo "   1. Edite o arquivo .env com suas chaves de API"
echo "   2. Execute: docker-compose up -d"
echo "   3. Acesse o cockpit em: http://localhost:3002"
echo "   4. Acesse a API em: http://localhost:8000"
echo "   5. Acesse o n8n em: http://localhost:5678"
echo ""
echo "📚 Documentação completa em: docs/SETUP.md"
echo ""
