# Skill: transcribe

**Camada:** 6 — Vídeo & Edição  
**Ferramenta Base:** `faster-whisper`  
**Versão:** 2.0.0

## Descrição

Transcreve áudio de vídeos para texto com timestamps precisos usando `faster-whisper`, uma implementação otimizada do Whisper da OpenAI. Suporta múltiplos idiomas e modelos de diferentes tamanhos.

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `transcribe` | Transcreve um arquivo de áudio/vídeo | `audio_path: str`, `language: str` |
| `transcribe_with_timestamps` | Transcreve com timestamps por segmento | `audio_path: str` |
| `detect_language` | Detecta o idioma do áudio | `audio_path: str` |

## Exemplo de Uso

```python
from skills.transcribe.transcriber import Transcriber

transcriber = Transcriber()
result = transcriber.transcribe("storage/inputs/video.mp4", language="pt")
print(result["text"])
print(result["segments"])  # Lista de segmentos com timestamps
```

## Dependências

- `faster-whisper >= 0.10.0`

## Configuração

```env
WHISPER_MODEL=base  # Opções: tiny, base, small, medium, large-v2
```
