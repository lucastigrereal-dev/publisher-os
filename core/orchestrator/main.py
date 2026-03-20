#!/usr/bin/env python3
"""
Publisher OS — Orquestrador Central (Camada 3: Orquestração / Agentes)
Gerencia o fluxo de trabalho principal e invoca as sub-skills via PipelineBuilder.
"""

import argparse
import logging
import sys
import os
from typing import Optional, Dict, Any
from core.orchestrator.builder import PipelineBuilder
from supabase import create_client
import litellm

litellm.success_callback = ["langfuse"]
litellm.failure_callback = ["langfuse"]

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Skills
from skills.download.downloader import Downloader
from skills.transcribe.transcriber import Transcriber
from skills.video.clipper import Clipper
from skills.video.subtitler import Subtitler
from skills.video.composer import Composer
from skills.video.short_creator import ShortCreator
from skills.content.chapter_generator import ChapterGenerator
from skills.image.carousel import CarouselCreator
from skills.image.remover import BackgroundRemover
from skills.content.script_writer import ScriptWriter
from skills.trends.discovery import TrendsDiscovery
from skills.tts.narrator import Narrator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("publisher-os-orchestrator")


class PublisherOrchestrator:
    """Orquestrador central do Publisher OS."""

    def __init__(self):
        self.skills = self._init_skills()
        self.pipeline_builder = PipelineBuilder(self.skills)
        logger.info("🚀 PublisherOrchestrator inicializado com %d skills.", len(self.skills))

    def _init_skills(self) -> Dict[str, Any]:
        return {
            "download": Downloader(),
            "transcribe": Transcriber(),
            "video_clipper": Clipper(),
            "video_subtitler": Subtitler(),
            "video_composer": Composer(),
            "video_short_creator": ShortCreator(),
            "script_writer": ScriptWriter(),
            "content_chapter_generator": ChapterGenerator(),
            "image_carousel": CarouselCreator(),
            "image_background_remover": BackgroundRemover(),
            "trends": TrendsDiscovery(),
            "narrator": Narrator(),
        }

    def run_pipeline(self, pipeline_definition: Dict[str, Any]) -> Dict[str, Any]:
        """Executa um pipeline dinâmico a partir de uma definição."""
        validation = self.pipeline_builder.validate_pipeline_definition(pipeline_definition)
        if validation["status"] == "error":
            logger.error(f"❌ Pipeline inválido: {validation['message']}")
            return validation

        built = self.pipeline_builder.build_pipeline(pipeline_definition)
        if built["status"] == "error":
            logger.error(f"❌ Falha ao construir pipeline: {built['message']}")
            return built

        logger.info(f"▶️ Executando pipeline: {pipeline_definition.get("name")}")
        
        # Inserir job no Supabase
        job_data = {"pipeline_name": pipeline_definition.get("name"), "status": "running", "steps": []}
        response = supabase.table("jobs").insert(job_data).execute()
        job_id = response.data[0]["id"]
        
        results = {}
        for step in built["pipeline"]:
            skill_name = step["skill"]
            action_name = step["action"]
            inputs = step["inputs"]
            skill = self.skills.get(skill_name)
            if skill and hasattr(skill, action_name):
                logger.info(f"  → Executando skill {skill_name} / ação {action_name}")
                step_result = getattr(skill, action_name)(**inputs)
                results[f"{skill_name}.{action_name}"] = step_result
                
                # Atualizar status do step no Supabase
                supabase.table("jobs").update({"steps": job_data["steps"] + [{
                    "skill": skill_name,
                    "action": action_name,
                    "status": "completed",
                    "output": step_result
                }]}).eq("id", job_id).execute()
            else:
                logger.warning(f"  ⚠️ Skill {skill_name} ou ação {action_name} não encontrada.")
                # Atualizar status do job para erro no Supabase
                supabase.table("jobs").update({"status": "failed"}).eq("id", job_id).execute()
                return {"status": "error", "message": f"Skill {skill_name} ou ação {action_name} não encontrada."}

        # Atualizar status final do job no Supabase
        supabase.table("jobs").update({"status": "completed", "results": results}).eq("id", job_id).execute()
        return {"status": "success", "results": results}

        return {"status": "success", "results": results}

    def run_yt_to_shorts(self, url: str, num_shorts: int = 3) -> None:
        """Pipeline: YouTube → N Shorts."""
        logger.info(f"🎬 Pipeline: YouTube → {num_shorts} Shorts | URL: {url}")
        pipeline = {
            "name": "youtube_to_shorts",
            "steps": [
                {"skill": "download", "action": "download_video", "inputs": {"url": url}},
                {"skill": "transcribe", "action": "transcribe", "inputs": {"audio_path": "{{steps.download.output}}"}},
                {"skill": "short_creator", "action": "create_shorts", "inputs": {
                    "video_path": "{{steps.download.output}}",
                    "transcription": "{{steps.transcribe.output}}",
                    "num_shorts": num_shorts
                }},
            ]
        }
        result = self.run_pipeline(pipeline)
        logger.info(f"✅ Pipeline concluído: {result.get('status')}")

    def run_carousel(self, topic: str) -> None:
        """Pipeline: Tema → Carrossel Instagram."""
        logger.info(f"📸 Pipeline: Carrossel | Tema: {topic}")
        pipeline = {
            "name": "carousel_flow",
            "steps": [
                {"skill": "trends", "action": "get_trending_topics", "inputs": {"keyword": topic}},
                {"skill": "script_writer", "action": "generate_carousel_content", "inputs": {"topic": topic}},
                {"skill": "carousel", "action": "create_carousel", "inputs": {"content": "{{steps.script_writer.output}}"}},
            ]
        }
        result = self.run_pipeline(pipeline)
        logger.info(f"✅ Pipeline concluído: {result.get('status')}")


def main():
    parser = argparse.ArgumentParser(description="Publisher OS — Orquestrador Central")
    parser.add_argument("--mission", required=True, choices=[
        "yt-to-shorts", "carousel", "generate-chapters", "remove-bg"
    ], help="Missão a executar")
    parser.add_argument("--url", help="URL do vídeo (para yt-to-shorts)")
    parser.add_argument("--topic", help="Tema (para carousel)")
    parser.add_argument("--num_shorts", type=int, default=3, help="Número de shorts a gerar")
    parser.add_argument("--image_input", help="Caminho da imagem de entrada")
    parser.add_argument("--image_output", help="Caminho da imagem de saída")

    args = parser.parse_args()
    orchestrator = PublisherOrchestrator()

    if args.mission == "yt-to-shorts":
        if not args.url:
            logger.error("❌ --url é obrigatório para a missão yt-to-shorts")
            sys.exit(1)
        orchestrator.run_yt_to_shorts(args.url, args.num_shorts)

    elif args.mission == "carousel":
        if not args.topic:
            logger.error("❌ --topic é obrigatório para a missão carousel")
            sys.exit(1)
        orchestrator.run_carousel(args.topic)

    elif args.mission == "remove-bg":
        if not args.image_input or not args.image_output:
            logger.error("❌ --image_input e --image_output são obrigatórios para remove-bg")
            sys.exit(1)
        remover = orchestrator.skills.get("image_background_remover") # Corrigido para o nome da skill
        if remover:
            remover.remove_background(args.image_input, args.image_output)

    else:
        logger.error(f"❌ Missão '{args.mission}' não implementada.")
        sys.exit(1)


if __name__ == "__main__":
    main()
