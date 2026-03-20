import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class PipelineBuilder:
    """Constrói e valida pipelines de conteúdo dinamicamente a partir de definições."""

    def __init__(self, available_skills: Dict[str, Any]):
        self.available_skills = available_skills
        logger.info("🛠️ PipelineBuilder inicializado.")

    def build_pipeline(self, pipeline_definition: Dict[str, Any]) -> Dict[str, Any]:
        """Constrói um pipeline executável a partir de uma definição.

        Args:
            pipeline_definition: Um dicionário que descreve o pipeline, incluindo passos e skills.

        Returns:
            Um dicionário contendo o pipeline construído ou um erro.
        """
        pipeline_name = pipeline_definition.get("name", "unnamed_pipeline")
        logger.info(f"Construindo pipeline: {pipeline_name}")

        steps = pipeline_definition.get("steps", [])
        if not steps:
            return {"status": "error", "message": "Definição de pipeline sem passos."}

        executable_pipeline = []
        for i, step in enumerate(steps):
            skill_name = step.get("skill")
            action_name = step.get("action")
            inputs = step.get("inputs", {})

            if not skill_name or not action_name:
                return {"status": "error", "message": f"Passo {i+1} inválido: skill ou action ausente."}

            if skill_name not in self.available_skills:
                return {"status": "error", "message": f"Skill '{skill_name}' no passo {i+1} não encontrada."}
            
            # Em uma implementação real, você validaria se a action existe na skill
            # e se os inputs correspondem aos parâmetros esperados.

            executable_pipeline.append({
                "skill": skill_name,
                "action": action_name,
                "inputs": inputs
            })
        
        logger.info(f"✅ Pipeline '{pipeline_name}' construído com sucesso.")
        return {"status": "success", "pipeline": executable_pipeline}

    def validate_pipeline_definition(self, pipeline_definition: Dict[str, Any]) -> Dict[str, Any]:
        """Valida a estrutura de uma definição de pipeline."""
        # Implementação de validação mais robusta seria aqui
        if not isinstance(pipeline_definition, dict):
            return {"status": "error", "message": "Definição de pipeline deve ser um dicionário."}
        if "name" not in pipeline_definition:
            return {"status": "warning", "message": "Definição de pipeline sem nome."}
        if "steps" not in pipeline_definition or not isinstance(pipeline_definition["steps"], list):
            return {"status": "error", "message": "Definição de pipeline deve conter uma lista de 'steps'."}
        
        for i, step in enumerate(pipeline_definition["steps"]):
            if not isinstance(step, dict):
                return {"status": "error", "message": f"Passo {i+1} inválido: deve ser um dicionário."}
            if "skill" not in step or "action" not in step:
                return {"status": "error", "message": f"Passo {i+1} inválido: 'skill' e 'action' são obrigatórios."}
        
        return {"status": "success", "message": "Definição de pipeline válida."}

if __name__ == "__main__":
    # Exemplo de uso
    dummy_skills = {
        "download": {"download_video": True},
        "transcribe": {"transcribe_audio": True},
        "short_creator": {"create_shorts_from_transcription": True},
        "subtitler": {"burn_subtitles_to_shorts": True},
        "publishing": {"publish_to_instagram": True}
    }
    builder = PipelineBuilder(dummy_skills)

    pipeline_def = {
        "name": "youtube_to_instagram_shorts",
        "description": "Pipeline para converter vídeo do YouTube em shorts e publicar no Instagram.",
        "steps": [
            {"skill": "download", "action": "download_video", "inputs": {"video_url": "{{mission.video_url}}"}},
            {"skill": "transcribe", "action": "transcribe_audio", "inputs": {"audio_path": "{{steps.download.output.file_path}}"}},
            {"skill": "short_creator", "action": "create_shorts_from_transcription", "inputs": {"transcription": "{{steps.transcribe.output.text}}", "num_shorts": "{{mission.num_shorts}}"}},
            {"skill": "subtitler", "action": "burn_subtitles_to_shorts", "inputs": {"shorts": "{{steps.short_creator.output.shorts}}"}},
            {"skill": "publishing", "action": "publish_to_instagram", "inputs": {"media": "{{steps.subtitler.output.subtitled_shorts}}", "caption": "{{mission.caption}}"}}
        ]
    }

    validation_result = builder.validate_pipeline_definition(pipeline_def)
    print(f"Validação: {validation_result}")

    if validation_result["status"] == "success":
        built_pipeline = builder.build_pipeline(pipeline_def)
        print(f"Pipeline Construído: {built_pipeline}")
