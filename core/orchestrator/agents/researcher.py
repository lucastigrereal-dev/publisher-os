import os
import asyncio
import logging
from typing import Dict, Any, List

# Tentar importar GPTResearcher, se falhar, avisar que a dependência precisa ser instalada
try:
    from gpt_researcher import GPTResearcher
except ImportError:
    logging.warning("A biblioteca 'gpt-researcher' não está instalada. Por favor, instale-a com 'pip install gpt-researcher'.")
    GPTResearcher = None

logger = logging.getLogger(__name__)

class GPTResearcherSkill:
    """Skill para realizar pesquisa profunda na web e gerar relatórios usando GPT Researcher."""

    def __init__(self):
        if GPTResearcher is None:
            raise RuntimeError("GPT Researcher não está disponível. Por favor, instale a dependência.")
        logger.info("🧠 GPTResearcherSkill inicializada.")

    async def conduct_research(self, query: str, report_type: str = "research_report", report_source: str = "web", mcp_configs: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Conduz uma pesquisa profunda e retorna o resultado bruto."""
        logger.info(f"Iniciando pesquisa para a query: {query}")
        try:
            researcher = GPTResearcher(
                query=query,
                report_type=report_type,
                report_source=report_source,
                mcp_configs=mcp_configs
            )
            research_result = await researcher.conduct_research()
            return {"status": "success", "research_result": research_result}
        except Exception as e:
            logger.error(f"Erro ao conduzir pesquisa: {e}")
            return {"status": "error", "message": str(e)}

    async def write_report(self, research_result: Dict[str, Any], report_type: str = "research_report") -> Dict[str, Any]:
        """Gera um relatório a partir do resultado da pesquisa."""
        logger.info("Gerando relatório de pesquisa...")
        try:
            # GPTResearcher precisa ser instanciado com a query original para escrever o relatório
            # Isso é uma limitação da API atual do GPTResearcher, que espera o objeto completo
            # Para contornar, vamos simular a recriação do objeto com a query e o resultado
            # Idealmente, o conduct_research retornaria o objeto researcher para reuso.
            # Por simplicidade, e dado que o write_report do GPTResearcher não aceita o research_result diretamente,
            # vamos assumir que o research_result é o que seria o output do conduct_research
            # e que o report_type já foi definido na instanciação original.

            # A forma mais robusta seria re-instanciar GPTResearcher com a query original
            # e passar o research_result para um método que o utilize internamente.
            # Como a API do GPTResearcher espera que `write_report` seja chamado no mesmo objeto
            # que `conduct_research`, vamos fazer uma adaptação.

            # Se o research_result já é o relatório final, apenas o retornamos.
            if isinstance(research_result, str) and "report" in report_type:
                return {"status": "success", "report": research_result}
            
            # Caso contrário, precisamos de uma query para instanciar o GPTResearcher
            # e então chamar write_report. Isso implica que a query original deveria
            # ser passada junto com o research_result, ou que o research_result
            # contenha a query original.
            # Por enquanto, vamos assumir que o research_result é o relatório em si
            # ou que o método conduct_research já retorna o relatório formatado.
            # Se o GPTResearcher.write_report() espera ser chamado após conduct_research() no mesmo objeto,
            # a integração aqui precisaria ser mais complexa, talvez mantendo o objeto researcher.

            # Para o propósito desta skill, vamos simplificar:
            # Se conduct_research já retorna o relatório, então write_report é um no-op ou formata.
            # Se conduct_research retorna dados brutos, e write_report os formata, precisamos da query.

            # Vamos assumir que o `research_result` é o output do `conduct_research`
            # e que o `GPTResearcher` pode ser re-instanciado para gerar o relatório.
            # Isso é um hack e deve ser melhorado se a API do GPTResearcher permitir.
            # A melhor forma seria: `researcher_obj = await self.conduct_research(query, ...)`
            # e então `report = await researcher_obj.write_report()`

            # Para o exemplo, vamos assumir que o `research_result` já é o relatório ou um objeto que contém o relatório.
            # Se o GPTResearcher.write_report() precisa do objeto `researcher` que conduziu a pesquisa,
            # teríamos que modificar `conduct_research` para retornar o objeto `researcher`.

            # Simplificação: Se `research_result` é uma string, consideramos que já é o relatório.
            if isinstance(research_result, str):
                return {"status": "success", "report": research_result}
            
            # Se `research_result` é um dicionário e contém uma chave 'report', usamos isso.
            if isinstance(research_result, dict) and "report" in research_result:
                return {"status": "success", "report": research_result["report"]}

            # Caso contrário, é um cenário mais complexo que exige a query original.
            # Para evitar complexidade desnecessária agora, vamos retornar um erro.
            return {"status": "error", "message": "Formato de research_result inválido para gerar relatório. Requer a query original ou o relatório já formatado."}

        except Exception as e:
            logger.error(f"Erro ao gerar relatório: {e}")
            return {"status": "error", "message": str(e)}

    async def run_research_pipeline(self, query: str, report_type: str = "research_report", report_source: str = "web", mcp_configs: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Executa o pipeline completo de pesquisa e geração de relatório."""
        logger.info(f"Executando pipeline de pesquisa para: {query}")
        try:
            researcher = GPTResearcher(
                query=query,
                report_type=report_type,
                report_source=report_source,
                mcp_configs=mcp_configs
            )
            research_result = await researcher.conduct_research()
            report = await researcher.write_report()
            return {"status": "success", "report": report, "research_result": research_result}
        except Exception as e:
            logger.error(f"Erro no pipeline de pesquisa: {e}")
            return {"status": "error", "message": str(e)}

# Exemplo de uso (apenas para teste direto do script)
async def main():
    # Configurar variáveis de ambiente para teste
    os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")
    os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY", "YOUR_TAVILY_API_KEY")

    if not os.environ["OPENAI_API_KEY"] or os.environ["OPENAI_API_KEY"] == "YOUR_OPENAI_API_KEY":
        print("Por favor, defina a variável de ambiente OPENAI_API_KEY.")
        return
    if not os.environ["TAVILY_API_KEY"] or os.environ["TAVILY_API_KEY"] == "YOUR_TAVILY_API_KEY":
        print("Por favor, defina a variável de ambiente TAVILY_API_KEY.")
        return

    researcher_skill = GPTResearcherSkill()
    query = "As últimas tendências em inteligência artificial para criação de conteúdo em vídeo em 2024"
    
    print(f"Iniciando pesquisa para: {query}")
    result = await researcher_skill.run_research_pipeline(query)
    
    if result["status"] == "success":
        print("\n--- Relatório Final ---")
        print(result["report"])
    else:
        print(f"\n--- Erro na Pesquisa ---")
        print(result["message"])

if __name__ == "__main__":
    # Para rodar o main de teste, descomente a linha abaixo e configure as APIs
    # asyncio.run(main())
    pass
