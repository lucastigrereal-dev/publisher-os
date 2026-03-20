#!/usr/bin/env python3
"""
Publisher OS — ComfyUI Generator Skill (Camada 7: Geração de Conteúdo / Design)
Motor de geração de imagens utilizando a API do ComfyUI.
"""

import os
import logging
import json
import time
import requests
from pathlib import Path

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("publisher-os-comfyui-generator")

class ComfyUIGenerator:
    """Motor de geração de imagens utilizando a API do ComfyUI."""
    
    def __init__(self, comfyui_api_url="http://127.0.0.1:8188/prompt", output_dir="storage/outputs/images"):
        self.comfyui_api_url = comfyui_api_url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"✅ ComfyUIGenerator inicializado. API URL: {comfyui_api_url}")

    def _get_queue(self):
        """Obtém a fila de execução do ComfyUI."""
        try:
            response = requests.get(f"{self.comfyui_api_url.replace("/prompt", "/queue")}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro ao obter fila do ComfyUI: {e}")
            return None

    def _get_history(self, prompt_id):
        """Obtém o histórico de execução de um prompt específico."""
        try:
            response = requests.get(f"{self.comfyui_api_url.replace("/prompt", "/history")}/{prompt_id}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro ao obter histórico do ComfyUI: {e}")
            return None

    def _download_image(self, filename, subfolder, type_str):
        """Baixa uma imagem do ComfyUI."""
        url = f"{self.comfyui_api_url.replace("/prompt", "/view")}"
        params = {"filename": filename, "subfolder": subfolder, "type": type_str}
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            output_path = self.output_dir / filename
            with open(output_path, "wb") as f:
                f.write(response.content)
            logger.info(f"✅ Imagem baixada com sucesso: {output_path}")
            return str(output_path)
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro ao baixar imagem do ComfyUI: {e}")
            return None

    def generate_image(self, prompt, workflow_json_path=None, output_filename="generated_image.png", **kwargs):
        """Gera uma imagem usando o ComfyUI a partir de um prompt e um workflow JSON.
        
        Args:
            prompt (str): O prompt de texto para a geração da imagem.
            workflow_json_path (str, optional): Caminho para o arquivo JSON do workflow do ComfyUI.
                                                Se None, tenta usar um workflow padrão.
            output_filename (str, optional): Nome do arquivo de saída da imagem.
            **kwargs: Parâmetros adicionais para o workflow (ex: seed, steps, cfg, sampler_name).
        """
        logger.info(f"🚀 Iniciando geração de imagem com ComfyUI para prompt: {prompt}")
        
        if workflow_json_path:
            try:
                with open(workflow_json_path, "r") as f:
                    workflow = json.load(f)
            except FileNotFoundError:
                logger.error(f"❌ Workflow JSON não encontrado: {workflow_json_path}")
                return {"status": "error", "message": "Workflow JSON não encontrado."}
            except json.JSONDecodeError:
                logger.error(f"❌ Erro ao decodificar JSON do workflow: {workflow_json_path}")
                return {"status": "error", "message": "Erro ao decodificar JSON do workflow."}
        else:
            logger.error("❌ Nenhum workflow JSON fornecido. É necessário um workflow para gerar imagens.")
            return {"status": "error", "message": "Nenhum workflow JSON fornecido."}

        # Encontrar e substituir o prompt no workflow (exemplo simplificado)
        # Isso dependerá da estrutura exata do seu workflow JSON
        for node_id, node_data in workflow.items():
            if node_data.get("class_type") == "KSampler": # Exemplo para um nó KSampler
                if "seed" in kwargs:
                    node_data["inputs"]["seed"] = kwargs["seed"]
                if "steps" in kwargs:
                    node_data["inputs"]["steps"] = kwargs["steps"]
                if "cfg" in kwargs:
                    node_data["inputs"]["cfg"] = kwargs["cfg"]
                if "sampler_name" in kwargs:
                    node_data["inputs"]["sampler_name"] = kwargs["sampler_name"]
            elif node_data.get("class_type") == "CLIPTextEncode": # Exemplo para um nó de texto
                if "text" in node_data["inputs"]:
                    node_data["inputs"]["text"] = prompt

        payload = {"prompt": workflow}
        
        try:
            response = requests.post(self.comfyui_api_url, json=payload)
            response.raise_for_status()
            prompt_info = response.json()
            prompt_id = prompt_info["prompt_id"]
            logger.info(f"✅ Prompt enviado ao ComfyUI. ID: {prompt_id}")

            # Esperar pela conclusão da geração
            while True:
                queue_info = self._get_queue()
                if queue_info and not queue_info["queue_running"] and not queue_info["queue_pending"]:
                    break
                logger.info("⏳ Aguardando conclusão da geração no ComfyUI...")
                time.sleep(5) # Espera 5 segundos antes de verificar novamente
            
            # Obter histórico para encontrar o nome do arquivo gerado
            history = self._get_history(prompt_id)
            if history and prompt_id in history:
                outputs = history[prompt_id]["outputs"]
                for node_id, node_output in outputs.items():
                    if "images" in node_output:
                        for image_data in node_output["images"]:
                            filename = image_data["filename"]
                            subfolder = image_data["subfolder"]
                            type_str = image_data["type"]
                            downloaded_path = self._download_image(filename, subfolder, type_str)
                            if downloaded_path:
                                # Renomear para o nome de arquivo desejado
                                final_output_path = self.output_dir / output_filename
                                Path(downloaded_path).rename(final_output_path)
                                logger.info(f"✅ Imagem final salva como: {final_output_path}")
                                return {"status": "success", "file_path": str(final_output_path)}
            
            logger.error("❌ Nenhuma imagem gerada encontrada no histórico do ComfyUI.")
            return {"status": "error", "message": "Nenhuma imagem gerada encontrada."}

        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Erro na comunicação com a API do ComfyUI: {e}")
            return {"status": "error", "message": str(e)}
        except Exception as e:
            logger.error(f"❌ Erro inesperado na geração de imagem: {e}")
            return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # Exemplo de uso (requer que o ComfyUI esteja rodando e um workflow JSON)
    import argparse
    parser = argparse.ArgumentParser(description="Teste do ComfyUIGenerator Skill")
    parser.add_argument("prompt", help="Prompt para a geração da imagem")
    parser.add_argument("--workflow", help="Caminho para o arquivo JSON do workflow do ComfyUI")
    parser.add_argument("--output_name", default="generated_image.png", help="Nome do arquivo de saída")
    parser.add_argument("--seed", type=int, default=42, help="Seed para a geração")
    args = parser.parse_args()
    
    if not args.workflow:
        print("Por favor, forneça o caminho para um arquivo JSON de workflow do ComfyUI (--workflow).")
    else:
        generator = ComfyUIGenerator()
        result = generator.generate_image(
            prompt=args.prompt,
            workflow_json_path=args.workflow,
            output_filename=args.output_name,
            seed=args.seed
        )
        print(json.dumps(result, indent=2, ensure_ascii=False))
