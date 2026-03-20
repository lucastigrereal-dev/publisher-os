#!/usr/bin/env python3
"""
Publisher OS — Content Skill (Camada 7: Geração de Conteúdo / Design)
Motor de geração de roteiros, textos e detecção de momentos chave utilizando LLMs via LiteLLM.
"""

import os
import logging
import json
from pathlib import Path
from datetime import datetime

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-script-writer")

class ScriptWriter:
    """Motor de geração de roteiros, textos e detecção de momentos chave utilizando LLMs."""
    
    def __init__(self, model="openai/local-fast", api_key=None, base_url=None):
        self.model = model
        self.api_key = api_key or os.environ.get("LITELLM_MASTER_KEY", "sk-publisher-os")
        self.base_url = base_url or os.environ.get("LITELLM_PROXY_URL", "http://litellm:4000")
        
        # Verificar se LiteLLM está instalado
        try:
            import litellm
            logger.info(f"✅ LiteLLM encontrado. Usando modelo: {model}")
        except ImportError:
            logger.error("❌ LiteLLM não instalado. Instale-o com: pip install litellm")
            raise RuntimeError("LiteLLM não instalado.")

    def _call_llm(self, system_prompt, user_prompt, temperature=0.7, json_output=False):
        """Faz a chamada ao LLM via LiteLLM."""
        from litellm import completion
        
        logger.info(f"🚀 Chamando LLM ({self.model})...")
        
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
                return {"status": "success", "content": json.loads(content)}
            return {"status": "success", "content": content}
        except Exception as e:
            logger.error(f"❌ Erro na chamada ao LLM: {e}")
            return {"status": "error", "message": str(e)}

    def generate_reel_script(self, transcription, tone="dinâmico e viral"):
        """Gera um roteiro de Reel/Shorts baseado em uma transcrição."""
        system_prompt = f"Você é um roteirista especialista em vídeos curtos virais (Reels/Shorts). Seu tom é {tone}."
        user_prompt = f"Com base na transcrição abaixo, crie um roteiro de 30-60 segundos otimizado para retenção. Inclua um Hook forte, o conteúdo principal e um CTA claro.\n\nTranscrição:\n{transcription}"
        
        return self._call_llm(system_prompt, user_prompt)

    def generate_caption(self, script, platform="Instagram"):
        """Gera uma legenda para a plataforma especificada."""
        system_prompt = f"Você é um Social Media Manager especialista em {platform}."
        user_prompt = f"Crie uma legenda engajadora para o vídeo baseado no seguinte roteiro. Inclua 5 hashtags relevantes.\n\nRoteiro:\n{script}"
        
        return self._call_llm(system_prompt, user_prompt)

    def find_interesting_moments(self, transcription_segments, min_clips=3, max_clips=10):
        """Usa LLM para identificar momentos interessantes de segmentos de transcrição para shorts."""
        # Formatar os segmentos de transcrição para o LLM
        transcript_text = ""
        for i, segment in enumerate(transcription_segments):
            start_time = str(datetime.utcfromtimestamp(segment["start"]).strftime("%H:%M:%S"))
            end_time = str(datetime.utcfromtimestamp(segment["end"]).strftime("%H:%M:%S"))
            transcript_text += f"[{start_time} - {end_time}] {segment['text']}\n"
        
        # Criar prompt para o LLM
        system_prompt = "Você é um editor de vídeo especialista em encontrar os momentos mais cativantes em vídeos longos para criar shorts virais."
        user_prompt = f"""
        Aqui está uma transcrição com timestamps:
        
        {transcript_text}
        
        Por favor, identifique {min_clips}-{max_clips} momentos que seriam ótimos clipes curtos (45-60 segundos cada). Foque em:
        1. Declarações ou histórias interessantes
        2. Momentos emocionais
        3. Revelações ou insights surpreendentes
        4. Segmentos citáveis ou memoráveis
        5. Momentos auto-contidos que funcionam bem isoladamente
        
        Formate sua resposta como um JSON com esta estrutura:
        {{
          "clips": [
            {{
              "start": "mm:ss",
              "end": "mm:ss",
              "reason": "breve explicação",
              "caption": "legenda sugerida"
            }},
            ...
          ]
        }}
        """
        
        llm_response = self._call_llm(system_prompt, user_prompt, json_output=True)
        
        if llm_response["status"] == "success":
            return {"status": "success", "clips": llm_response["content"].get("clips", [])}
        else:
            logger.error(f"❌ Falha ao encontrar momentos interessantes com LLM: {llm_response['message']}")
            # Fallback simples se o LLM falhar
            clips = []
            if len(transcription_segments) > 0:
                # Pega o primeiro e o último segmento como fallback
                clips.append({"start": str(datetime.utcfromtimestamp(transcription_segments[0]["start"]).strftime("%H:%M:%S")),
                              "end": str(datetime.utcfromtimestamp(transcription_segments[0]["end"]).strftime("%H:%M:%S")),
                              "reason": "Fallback: Primeiro segmento",
                              "caption": transcription_segments[0]["text"][:100]})
                if len(transcription_segments) > 1:
                    clips.append({"start": str(datetime.utcfromtimestamp(transcription_segments[-1]["start"]).strftime("%H:%M:%S")),
                                  "end": str(datetime.utcfromtimestamp(transcription_segments[-1]["end"]).strftime("%H:%M:%S")),
                                  "reason": "Fallback: Último segmento",
                                  "caption": transcription_segments[-1]["text"][:100]})
            return {"status": "error", "message": llm_response["message"], "clips": clips}

if __name__ == "__main__":
    # Exemplo rápido de teste
    import argparse
    parser = argparse.ArgumentParser(description="Teste do ScriptWriter Skill")
    parser.add_argument("text", help="Texto ou transcrição para processar")
    parser.add_argument("--type", choices=["script", "caption", "hooks"], default="script", help="Tipo de geração")
    args = parser.parse_args()
    
    writer = ScriptWriter()
    if args.type == "script":
        result = writer.generate_reel_script(args.text)
    elif args.type == "caption":
        result = writer.generate_caption(args.text)
    elif args.type == "hooks":
        # Simular segmentos de transcrição para teste de hooks
        test_segments = [
            {"start": 0.0, "end": 10.0, "text": "Olá a todos, hoje vamos falar sobre inteligência artificial e seu impacto no futuro."}, 
            {"start": 11.0, "end": 25.0, "text": "A IA está revolucionando diversas indústrias, desde a saúde até o entretenimento, criando novas oportunidades."}, 
            {"start": 26.0, "end": 40.0, "text": "Mas também existem desafios éticos e sociais que precisamos considerar com muito cuidado."}, 
            {"start": 41.0, "end": 55.0, "text": "Como podemos garantir que a IA seja usada para o bem da humanidade e não para propósitos maliciosos?"},
            {"start": 56.0, "end": 65.0, "text": "Essa é a grande questão do nosso tempo, e a resposta está em nossas mãos."}
        ]
        result = writer.find_interesting_moments(test_segments, min_clips=2, max_clips=3)
        
    if result["status"] == "success":
        if args.type != "hooks":
            print(f"\n--- Resultado ---\n{json.dumps(result['content'], indent=2, ensure_ascii=False)}\n")
        else:
            print(f"\n--- Resultado ---\n{json.dumps(result['clips'], indent=2, ensure_ascii=False)}\n")
    else:
        print(f"❌ Erro: {result['message']}")
