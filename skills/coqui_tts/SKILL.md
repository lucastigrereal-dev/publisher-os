# Skill: coqui_tts

**Camada:** 6 — Vídeo & Edição  
**Ferramenta Base:** `Coqui-TTS`  
**Versão:** 2.0.0

## Descrição

Geração de voz de alta qualidade e clonagem de voz usando Coqui-TTS. Permite criar narrações com vozes personalizadas a partir de amostras de áudio de apenas 3-5 segundos.

## Serviço Docker

| Serviço | Porta | API |
|---------|-------|-----|
| `coqui-tts` | 8505 | REST API |

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `synthesize` | Sintetiza texto em voz | `text: str`, `speaker_wav: str`, `language: str` |
| `clone_voice` | Clona uma voz a partir de amostra | `text: str`, `reference_audio: str` |
| `list_speakers` | Lista vozes disponíveis | — |

## Exemplo de Uso

```python
from skills.coqui_tts.synthesizer import CoquiTTSSynthesizer

synth = CoquiTTSSynthesizer()
audio_path = synth.synthesize(
    text="Bem-vindo ao Publisher OS!",
    speaker_wav="storage/assets/voice_sample.wav",
    language="pt"
)
```

## Configuração

```env
COQUI_TTS_API_URL=http://localhost:8505
```
