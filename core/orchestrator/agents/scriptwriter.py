import logging
from typing import Dict, Any, List

from skills.content.script_writer import ScriptWriter
from skills.instructor_parser.parser import InstructorParser
from skills.outlines_parser.parser import OutlinesParser
from pydantic import BaseModel

logger = logging.getLogger(__name__)

class ScriptWriterAgent:
    """Agente especialista na criação de roteiros, hooks e textos para conteúdo."""

    def __init__(self):
        self.script_writer_skill = ScriptWriter()
        self.instructor_parser = InstructorParser()
        self.outlines_parser = OutlinesParser()
        logger.info("✍️ ScriptWriterAgent inicializado.")

    def generate_script(self, topic: str, format: str, duration: str, persona: str = "default") -> Dict[str, Any]:
        """Gera um roteiro completo para um determinado tópico, formato e duração."""
        logger.info(f"ScriptWriterAgent: Gerando roteiro para \'{topic}\' no formato \'{format}\' ({duration})...")
        result = self.script_writer_skill.generate_script(topic, format, duration, persona)
        if result["status"] == "success":
            logger.info(f"ScriptWriterAgent: Roteiro para \'{topic}\' gerado com sucesso.")
        else:
            logger.error(f"ScriptWriterAgent: Falha ao gerar roteiro para \'{topic}\' : {result['message']}")
        return result

    def find_hooks(self, transcription_segments: List[Dict[str, Any]], num_hooks: int = 3) -> Dict[str, Any]:
        """Identifica os melhores ganchos (hooks) em uma transcrição."""
        logger.info(f"ScriptWriterAgent: Encontrando {num_hooks} hooks na transcrição...")
        result = self.script_writer_skill.find_interesting_moments(transcription_segments, num_hooks)
        if result["status"] == "success":
            logger.info(f"ScriptWriterAgent: {len(result['moments'])} hooks encontrados.")
        else:
            logger.error(f"ScriptWriterAgent: Falha ao encontrar hooks: {result['message']}")
        return result

    def generate_caption(self, content_summary: str, platform: str, tone: str = "engaging") -> Dict[str, Any]:
        """Gera uma legenda otimizada para uma plataforma específica."""
        logger.info(f"ScriptWriterAgent: Gerando legenda para \'{platform}\' com tom \'{tone}\'...")
        result = self.script_writer_skill.generate_caption(content_summary, platform, tone)
        if result["status"] == "success":
            logger.info(f"ScriptWriterAgent: Legenda para \'{platform}\' gerada com sucesso.")
        else:
            logger.error(f"ScriptWriterAgent: Falha ao gerar legenda para \'{platform}\' : {result['message']}")
        return result

    def parse_with_instructor(self, llm_output: str, pydantic_model: Type[BaseModel]) -> Dict[str, Any]:
        """Faz parsing de output de LLM para um modelo Pydantic usando Instructor."""
        logger.info("ScriptWriterAgent: Fazendo parsing com Instructor...")
        return self.instructor_parser.parse_output(llm_output, pydantic_model)

    def parse_with_outlines(self, llm_output: str, regex_pattern: str) -> Dict[str, Any]:
        """Faz parsing de output de LLM usando regex com Outlines."""
        logger.info("ScriptWriterAgent: Fazendo parsing com Outlines...")
        return self.outlines_parser.parse_output(llm_output, regex_pattern)

# Exemplo de uso (apenas para teste direto do script)
if __name__ == "__main__":
    # Exemplo de uso simulado
    pass
