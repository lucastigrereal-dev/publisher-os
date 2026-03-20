#!/usr/bin/env python3
"""
Publisher OS — Instructor Parser Skill (Camada 7 & 2)
Motor para garantir saídas estruturadas de LLMs usando Pydantic e a biblioteca Instructor.
"""

import os
import logging
import json
from pathlib import Path
from pydantic import BaseModel
from typing import Type, Any

# Importar Instructor e LiteLLM
try:
    import instructor
    from litellm import completion
except ImportError:
    logging.error("❌ Instructor ou LiteLLM não instalados. Instale-os com: pip install instructor litellm")
    raise RuntimeError("Instructor ou LiteLLM não instalados.")

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-instructor-parser")

class InstructorParser:
    """Classe para garantir saídas estruturadas de LLMs usando Instructor e Pydantic."""
    
    def __init__(self, model="gpt-4o-mini", api_key=None, base_url=None):
        self.model = model
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = base_url or os.environ.get("LITELLM_PROXY_URL")
        
        # Inicializar o cliente do Instructor com LiteLLM
        try:
            self.client = instructor.from_litellm(completion, model=self.model, api_key=self.api_key, base_url=self.base_url)
            logger.info(f"✅ Instructor inicializado com LiteLLM e modelo: {model}")
        except Exception as e:
            logger.error(f"❌ Erro ao inicializar Instructor com LiteLLM: {e}")
            raise RuntimeError(f"Erro ao inicializar Instructor: {e}")

    def parse_with_pydantic(self, text_input: str, pydantic_model: Type[BaseModel], system_prompt: str = None, user_prompt_template: str = "{text_input}", max_retries: int = 3) -> dict:
        """Extrai dados estruturados de um texto usando um modelo Pydantic e Instructor.

        Args:
            text_input (str): O texto de entrada a ser analisado.
            pydantic_model (Type[BaseModel]): O modelo Pydantic que define a estrutura de saída esperada.
            system_prompt (str, optional): Prompt de sistema para guiar o LLM. Se None, um padrão será usado.
            user_prompt_template (str, optional): Template para o prompt do usuário. Deve conter '{text_input}'.
            max_retries (int, optional): Número máximo de retentativas em caso de falha na validação.

        Returns:
            dict: Um dicionário com o status ('success' ou 'error') e o output parseado ou mensagem de erro.
        """
        logger.info(f"🚀 Iniciando parsing estruturado com Instructor para o modelo {pydantic_model.__name__}")
        
        if system_prompt is None:
            system_prompt = f"Você é um assistente útil que extrai informações no formato JSON estritamente de acordo com o esquema Pydantic fornecido. A saída deve ser um objeto JSON válido que corresponda ao modelo {pydantic_model.__name__}."

        user_prompt = user_prompt_template.format(text_input=text_input)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]

        try:
            parsed_output = self.client.chat.completions.create(
                response_model=pydantic_model,
                messages=messages,
                max_retries=max_retries
            )
            logger.info(f"✅ Parsing estruturado concluído com sucesso para {pydantic_model.__name__}.")
            return {"status": "success", "parsed_output": parsed_output}
        except Exception as e:
            logger.error(f"❌ Erro no parsing estruturado com Instructor: {e}")
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Exemplo de uso
    import argparse
    from typing import List

    class Product(BaseModel):
        name: str
        price: float
        in_stock: bool

    class VideoSummary(BaseModel):
        title: str
        main_topics: List[str]
        sentiment: str

    parser = argparse.ArgumentParser(description="Teste do InstructorParser Skill")
    parser.add_argument("text", help="Texto de entrada para o parsing")
    parser.add_argument("--model_type", choices=["product", "summary"], default="product", help="Tipo de modelo Pydantic a ser usado")
    args = parser.parse_args()

    parser_skill = InstructorParser()

    if args.model_type == "product":
        result = parser_skill.parse_with_pydantic(
            text_input=args.text,
            pydantic_model=Product,
            system_prompt="Extraia as informações do produto no formato Product JSON.",
            user_prompt_template="Analise o seguinte texto e extraia os detalhes do produto: {text_input}"
        )
    elif args.model_type == "summary":
        result = parser_skill.parse_with_pydantic(
            text_input=args.text,
            pydantic_model=VideoSummary,
            system_prompt="Extraia um resumo do vídeo no formato VideoSummary JSON.",
            user_prompt_template="Resuma o conteúdo do vídeo abaixo, identificando o título, tópicos principais e sentimento geral: {text_input}"
        )

    if result["status"] == "success":
        print("\n--- Output Parseado ---")
        print(result["parsed_output"].model_dump_json(indent=2))
    else:
        print(f"❌ Erro: {result['message']}")
