# Skill: tts (Kokoro TTS)

**Camada:** 6 — Vídeo & Edição  
**Ferramenta Base:** `Kokoro TTS` (hexgrad/kokoro)  
**Versão:** 2.0.0

## Descrição

Converte texto em narração de áudio natural usando o modelo Kokoro TTS — um modelo de síntese de voz de alta qualidade, executado localmente sem custo por token. Ideal para voiceovers de reels e vídeos faceless.

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `narrate` | Converte texto em áudio | `text: str`, `output_name: str`, `voice: str` |
| `list_voices` | Lista vozes disponíveis | — |
| `narrate_with_timestamps` | Gera áudio com timestamps por frase | `text: str` |

## Exemplo de Uso

```python
from skills.tts.narrator import Narrator

narrator = Narrator()
audio_path = narrator.narrate(
    text="Bem-vindo ao Publisher OS, seu sistema de produção de conteúdo.",
    output_name="intro_reel",
    voice="af_heart"
)
print(f"Áudio gerado em: {audio_path}")
```

## Dependências

- `kokoro` (instalar via pip: `pip install kokoro`)
- `soundfile`

## Configuração

```env
KOKORO_TTS_VOICE=af_heart  # Voz padrão
```

## Vozes Disponíveis

| Voz | Idioma | Estilo |
|-----|--------|--------|
| `af_heart` | Inglês (EUA) | Feminino, caloroso |
| `af_bella` | Inglês (EUA) | Feminino, claro |
| `am_adam` | Inglês (EUA) | Masculino, neutro |
| `bf_emma` | Inglês (UK) | Feminino, britânico |
