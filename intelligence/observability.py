"""
Integração com Langfuse para observabilidade dos agentes.
Já temos Langfuse rodando no Docker.
"""
import os
import logging

logger = logging.getLogger("observability")


def get_langfuse_callback():
    """Retorna callback do Langfuse pra CrewAI, ou None se não configurado."""
    try:
        from langfuse.callback import CallbackHandler
        handler = CallbackHandler(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY", "pk-pub-jarvis"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY", "sk-pub-jarvis"),
            host=os.getenv("LANGFUSE_HOST", "http://langfuse:3000")
        )
        logger.info("Langfuse callback configurado")
        return handler
    except Exception as e:
        logger.warning(f"Langfuse não disponível: {e}")
        return None
