#!/usr/bin/env python3
"""
Publisher OS — Chapter Generator Skill (Camada 7: Geração de Conteúdo / Design)
Motor de geração de capítulos otimizados para YouTube a partir de transcrições de vídeo, utilizando LLMs via LiteLLM.
"""

import os
import logging
import json
import re
from pathlib import Path
from datetime import datetime

# Importar LiteLLM
try:
    import litellm
except ImportError:
    logging.error("❌ LiteLLM não instalado. Instale-o com: pip install litellm")
    raise RuntimeError("LiteLLM não instalado.")

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-chapter-generator")

class ChapterGenerator:
    """Classe para gerar marcadores de capítulo para vídeos do YouTube usando LLMs."""

    def __init__(self, model="gpt-4o-mini", api_key=None, base_url=None):
        self.model = model
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = base_url or os.environ.get("LITELLM_PROXY_URL")
        logger.info(f"✅ ChapterGenerator inicializado. Usando modelo: {model}")

    def _format_time(self, seconds):
        """Formata segundos para o formato MM:SS ou HH:MM:SS para YouTube."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        
        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        else:
            return f"{minutes:02d}:{seconds:02d}"

    def _call_llm(self, system_prompt, user_prompt, temperature=0.7, json_output=True):
        """Faz a chamada ao LLM via LiteLLM."""
        from litellm import completion
        
        logger.info(f"🚀 Chamando LLM ({self.model}) para gerar capítulos...")
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        try:
            response = completion(
                model=self.model,
                messages=messages,
                temperature=temperature,
                api_key=self.api_key,
                base_url=self.base_url,
                response_format={"type": "json_object"} if json_output else {"type": "text"}
            )
            content = response.choices[0].message.content
            logger.info("✅ Resposta do LLM recebida.")
            if json_output:
                try:
                    return {"status": "success", "content": json.loads(content)}
                except json.JSONDecodeError:
                    logger.error(f"❌ Erro ao decodificar JSON da resposta do LLM: {content}")
                    return {"status": "error", "message": "Erro ao decodificar JSON da resposta do LLM."}
            return {"status": "success", "content": content}
        except Exception as e:
            logger.error(f"❌ Erro na chamada ao LLM: {e}")
            return {"status": "error", "message": str(e)}

    def generate_chapters(self, transcription_segments, video_duration, min_chapters=5, max_chapters=15):
        """Usa LLM para identificar pontos lógicos de capítulo a partir de segmentos de transcrição."""
        
        # Formatar os dados da transcrição para o LLM
        transcript_text = ""
        for i, segment in enumerate(transcription_segments):
            start_time = self._format_time(segment["start"])
            end_time = self._format_time(segment["end"])
            transcript_text += f"[{start_time} - {end_time}] {segment['text']}\n"
        
        # Calcular duração do vídeo em minutos
        duration_minutes = video_duration / 60
        
        # Criar prompt para o LLM
        system_prompt = "Você é um editor de vídeo profissional especializado em criar marcadores de capítulo eficazes para o YouTube."
        user_prompt = f"""
        Aqui está uma transcrição de um vídeo que tem {duration_minutes:.1f} minutos de duração. 
        A transcrição inclui timestamps no formato [HH:MM:SS].
        
        TRANSCRIÇÃO:
        {transcript_text}
        
        Por favor, gere {min_chapters}-{max_chapters} marcadores de capítulo lógicos para este vídeo, dividindo-o em seções significativas.
        
        REQUISITOS:
        1. O primeiro capítulo DEVE começar em 00:00.
        2. Os capítulos devem representar divisões tópicas naturais ou momentos chave.
        3. Escolha títulos de capítulo concisos, mas descritivos (3-7 palavras cada).
        4. Garanta que os intervalos de tempo entre os capítulos não sejam muito curtos (pelo menos 10+ segundos).
        5. Distribua os capítulos de forma razoavelmente uniforme ao longo do vídeo, mas priorize as transições de conteúdo.
        
        Formate sua resposta como JSON com esta estrutura:
        {{
          "chapters": [
            {{
              "time": "00:00",
              "title": "Introdução ao Tópico"
            }},
            {{
              "time": "01:23",
              "title": "Primeiro Ponto Principal"
            }},
            ...
          ]
        }}
        
        Certifique-se de que TODOS os timestamps estejam no formato MM:SS ou HH:MM:SS exigido pelo YouTube.
        """
        
        llm_response = self._call_llm(system_prompt, user_prompt, json_output=True)
        
        if llm_response["status"] == "success":
            chapters_data = llm_response["content"].get("chapters", [])
            # Garantir que o primeiro capítulo é 00:00
            if not chapters_data or chapters_data[0]["time"] != "00:00":
                chapters_data.insert(0, {"time": "00:00", "title": "Introdução"})
            
            formatted_chapters = self._format_chapters_for_youtube(chapters_data)
            return {"status": "success", "chapters": chapters_data, "chapters_text": formatted_chapters}
        else:
            logger.error(f"❌ Falha ao gerar capítulos com LLM: {llm_response['message']}")
            # Fallback simples se o LLM falhar
            return self._fallback_extraction(transcription_segments, video_duration)

    def _fallback_extraction(self, transcription_segments, video_duration):
        """Método de fallback simples se a chamada ao LLM falhar."""
        logger.warning("⚠️ Usando método de fallback para geração de capítulos.")
        chapters = []
        
        # Sempre incluir introdução em 00:00
        chapters.append({"time": "00:00", "title": "Introdução"})
        
        # Criar capítulos espaçados uniformemente
        num_chapters = 5  # Padrão para 5 capítulos mínimos
        segment_duration = video_duration / num_chapters
        
        for i in range(1, num_chapters):
            chapter_time = i * segment_duration
            
            # Encontrar o segmento de transcrição mais próximo a este tempo
            closest_segment = None
            min_time_diff = float('inf')
            
            for segment in transcription_segments:
                time_diff = abs(segment["start"] - chapter_time)
                if time_diff < min_time_diff:
                    min_time_diff = time_diff
                    closest_segment = segment
            
            # Gerar um título simples a partir do texto do segmento
            if closest_segment:
                title_text = closest_segment["text"].strip()
                if len(title_text) > 40:
                    title_text = title_text[:37] + "..."
                
                chapters.append({
                    "time": self._format_time(closest_segment["start"]),
                    "title": title_text
                })
        
        formatted_chapters = self._format_chapters_for_youtube(chapters)
        return {"status": "success", "chapters": chapters, "chapters_text": formatted_chapters}

    def _format_chapters_for_youtube(self, chapters):
        """Formata os capítulos para o formato pronto para YouTube."""
        if not chapters:
            return "Nenhum capítulo gerado."
        
        # Garantir que o primeiro capítulo começa em 00:00
        has_zero_start = False
        for chapter in chapters:
            if chapter["time"] == "00:00":
                has_zero_start = True
                break
        
        if not has_zero_start:
            chapters.insert(0, {"time": "00:00", "title": "Introdução"})
        
        # Ordenar capítulos por tempo
        chapters.sort(key=lambda x: self._time_to_seconds(x["time"]))
        
        # Formatar para a descrição do YouTube
        youtube_format = ""
        for chapter in chapters:
            youtube_format += f"{chapter['time']} {chapter['title']}\n"
        
        return youtube_format

    def _time_to_seconds(self, time_str):
        """Converte string de tempo (MM:SS ou HH:MM:SS) para segundos para ordenação."""
        parts = time_str.split(":")
        if len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
        elif len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        else:
            return 0

if __name__ == "__main__":
    # Exemplo de uso
    import argparse
    parser = argparse.ArgumentParser(description="Teste do ChapterGenerator Skill")
    parser.add_argument("--duration", type=int, required=True, help="Duração total do vídeo em segundos")
    parser.add_argument("--transcription_file", help="Caminho para o arquivo JSON da transcrição (segmentos)")
    args = parser.parse_args()

    if args.transcription_file:
        try:
            with open(args.transcription_file, "r") as f:
                transcription_segments = json.load(f)
        except FileNotFoundError:
            print(f"Erro: Arquivo de transcrição não encontrado em {args.transcription_file}")
            exit(1)
        except json.JSONDecodeError:
            print(f"Erro: Arquivo de transcrição inválido (JSON) em {args.transcription_file}")
            exit(1)
    else:
        # Exemplo de segmentos de transcrição para teste
        transcription_segments = [
            {"start": 0.0, "end": 15.0, "text": "Bem-vindos ao nosso canal! Hoje vamos explorar o fascinante mundo da inteligência artificial."},
            {"start": 16.0, "end": 45.0, "text": "A IA está transformando indústrias, desde a automação de tarefas até a criação de arte e música."},
            {"start": 46.0, "end": 75.0, "text": "Discutiremos os avanços recentes em modelos de linguagem como GPT-4 e como eles estão impactando a comunicação."},
            {"start": 76.0, "end": 105.0, "text": "Também abordaremos os desafios éticos e a importância da IA responsável para o futuro da sociedade."},
            {"start": 106.0, "end": 135.0, "text": "Veremos aplicações práticas da IA no dia a dia, como assistentes virtuais e sistemas de recomendação."},
            {"start": 136.0, "end": 165.0, "text": "E, claro, não podemos esquecer o papel da IA na otimização de processos e na tomada de decisões estratégicas."},
            {"start": 166.0, "end": 195.0, "text": "Concluindo, a IA é uma ferramenta poderosa que, se usada corretamente, pode trazer benefícios incríveis para a humanidade."},
            {"start": 196.0, "end": 210.0, "text": "Não se esqueça de curtir, compartilhar e se inscrever para mais conteúdo sobre tecnologia e inovação!"}
        ]

    generator = ChapterGenerator()
    result = generator.generate_chapters(transcription_segments, args.duration)
    
    if result["status"] == "success":
        print("\n--- Capítulos Gerados ---")
        print(result["chapters_text"])
    else:
        print(f"❌ Erro: {result['message']}")
