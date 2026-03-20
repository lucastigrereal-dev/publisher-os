#!/usr/bin/env python3
"""
Publisher OS — Transcribe Skill (Camada 6: Vídeo / Edição)
Motor principal utilizando faster-whisper para transcrição local de áudio, com opções de modelo e tipo de computação.
"""

import os
import json
import logging
from pathlib import Path

# Configuração de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("publisher-os-transcriber")

class Transcriber:
    """Motor de transcrição utilizando faster-whisper."""
    
    def __init__(self, model_size="base", device="cpu", compute_type="int8"):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.model = None
        
        # O modelo será carregado sob demanda (lazy loading)
        logger.info(f"✅ Transcriber inicializado com modelo {model_size}, device {device}, compute_type {compute_type}.")

    def _load_model(self):
        """Carrega o modelo faster-whisper se ainda não estiver carregado."""
        if self.model is None:
            try:
                from faster_whisper import WhisperModel
                logger.info(f"⏳ Carregando modelo Whisper {self.model_size}...")
                self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
                logger.info("✅ Modelo carregado com sucesso.")
            except ImportError:
                logger.error("❌ faster-whisper não instalado. Instale-o com: pip install faster-whisper")
                raise RuntimeError("faster-whisper não instalado.")
            except Exception as e:
                logger.error(f"❌ Erro ao carregar modelo: {e}")
                raise

    def transcribe(self, audio_path, language=None, beam_size=5, vad_filter=True):
        """Transcreve o áudio e retorna texto e segmentos com timestamps."""
        self._load_model()
        logger.info(f"🚀 Iniciando transcrição de: {audio_path}")
        
        try:
            segments, info = self.model.transcribe(str(audio_path), beam_size=beam_size, language=language, vad_filter=vad_filter)
            
            logger.info(f"🔍 Idioma detectado: {info.language} com probabilidade {info.language_probability:.2f}")
            
            results = []
            full_text = ""
            for segment in segments:
                results.append({
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text.strip()
                })
                full_text += segment.text + " "
            
            logger.info(f"✅ Transcrição concluída. {len(results)} segmentos processados.")
            return {
                "status": "success",
                "text": full_text.strip(),
                "segments": results,
                "language": info.language,
                "duration": info.duration
            }
        except Exception as e:
            logger.error(f"❌ Erro na transcrição: {e}")
            return {"status": "error", "message": str(e)}

    def save_as_json(self, result, output_path):
        """Salva o resultado da transcrição em formato JSON."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            logger.info(f"✅ Transcrição salva em JSON: {output_path}")
            return True
        except Exception as e:
            logger.error(f"❌ Erro ao salvar JSON: {e}")
            return False

if __name__ == "__main__":
    # Exemplo rápido de teste
    import argparse
    parser = argparse.ArgumentParser(description="Teste do Transcribe Skill")
    parser.add_argument("audio", help="Caminho do arquivo de áudio para transcrever")
    parser.add_argument("--model", default="base", help="Tamanho do modelo (tiny, base, small, medium, large-v3)")
    parser.add_argument("--device", default="cpu", help="Dispositivo para rodar o modelo (cpu, cuda)")
    parser.add_argument("--compute_type", default="int8", help="Tipo de computação (int8, float16, float32)")
    args = parser.parse_args()
    
    tr = Transcriber(model_size=args.model, device=args.device, compute_type=args.compute_type)
    result = tr.transcribe(args.audio)
    if result["status"] == "success":
        print(f"\n--- Transcrição ---\n{result['text']}\n")
        output_json = Path(args.audio).with_suffix(".json")
        tr.save_as_json(result, output_json)
