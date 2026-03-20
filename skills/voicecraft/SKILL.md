# Skill: voicecraft

**Camada:** 6 — Vídeo & Edição  
**Ferramenta Base:** `VoiceCraft`  
**Versão:** 2.0.0

## Descrição

Edição de fala zero-shot e TTS com controle de estilo usando VoiceCraft. Permite editar gravações de voz existentes, corrigir erros de pronúncia e gerar novas falas no mesmo estilo do locutor original.

## Serviço Docker

| Serviço | Porta | Interface |
|---------|-------|-----------|
| `voicecraft` | 8506 | Gradio UI |

## Ações Disponíveis

| Ação | Descrição | Parâmetros |
|------|-----------|------------|
| `edit_speech` | Edita um trecho de fala | `audio_path`, `original_transcript`, `new_text` |
| `generate_speech` | Gera fala no estilo de referência | `text: str`, `reference_audio: str` |

## Casos de Uso

- Corrigir erros de pronúncia em gravações de podcast
- Adicionar ou substituir trechos de narração sem regravar
- Gerar variações de um mesmo roteiro com a mesma voz

## Configuração

```env
VOICECRAFT_API_URL=http://localhost:8506
```
