import asyncio
import logging
from typing import Dict, Any, List, Optional

# Tentar importar Skyvern, se falhar, avisar que a dependência precisa ser instalada
try:
    from skyvern import Skyvern
    from playwright.async_api import Page, Browser
except ImportError:
    logging.warning("A biblioteca Skyvern ou Playwright não está instalada. Por favor, instale-a com \'pip install skyvern playwright\'.")
    Skyvern = None
    Page = None
    Browser = None

logger = logging.getLogger(__name__)

class SkyvernBrowserAutomator:
    """Skill para automação de navegador usando Skyvern, estendendo Playwright com capacidades de IA."""

    def __init__(self, api_key: Optional[str] = None, base_url: str = "http://localhost:8000"):
        if Skyvern is None:
            raise RuntimeError("Skyvern não está disponível. Por favor, instale a dependência.")
        
        self.api_key = api_key
        self.base_url = base_url
        self.skyvern_instance: Optional[Skyvern] = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        logger.info("🌐 SkyvernBrowserAutomator inicializado.")

    async def initialize(self):
        """Inicializa a instância do Skyvern e o navegador."""
        if self.api_key:
            self.skyvern_instance = Skyvern(api_key=self.api_key, base_url=self.base_url)
        else:
            self.skyvern_instance = Skyvern.local(base_url=self.base_url)
        
        self.browser = await self.skyvern_instance.launch_cloud_browser() # ou launch_local_browser()
        self.page = await self.browser.get_working_page()
        logger.info("Skyvern e navegador inicializados com sucesso.")

    async def go_to_page(self, url: str) -> Dict[str, Any]:
        """Navega para uma URL específica."""
        if not self.page:
            return {"status": "error", "message": "Navegador não inicializado. Chame initialize() primeiro.", "url": url}
        try:
            await self.page.goto(url)
            logger.info(f"Navegou para: {url}")
            return {"status": "success", "message": f"Navegou para {url}", "url": url}
        except Exception as e:
            logger.error(f"Erro ao navegar para {url}: {e}")
            return {"status": "error", "message": str(e), "url": url}

    async def act(self, prompt: str) -> Dict[str, Any]:
        """Executa uma ação no navegador usando linguagem natural."""
        if not self.page:
            return {"status": "error", "message": "Navegador não inicializado. Chame initialize() primeiro.", "prompt": prompt}
        try:
            await self.page.act(prompt)
            logger.info(f"Ação executada: {prompt}")
            return {"status": "success", "message": f"Ação '{prompt}' executada.", "prompt": prompt}
        except Exception as e:
            logger.error(f"Erro ao executar ação '{prompt}': {e}")
            return {"status": "error", "message": str(e), "prompt": prompt}

    async def extract(self, prompt: str, schema: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Extrai dados estruturados da página."""
        if not self.page:
            return {"status": "error", "message": "Navegador não inicializado. Chame initialize() primeiro.", "prompt": prompt}
        try:
            result = await self.page.extract(prompt, schema=schema)
            logger.info(f"Dados extraídos com prompt '{prompt}'.")
            return {"status": "success", "data": result, "prompt": prompt}
        except Exception as e:
            logger.error(f"Erro ao extrair dados com prompt '{prompt}': {e}")
            return {"status": "error", "message": str(e), "prompt": prompt}

    async def validate(self, prompt: str) -> Dict[str, Any]:
        """Valida o estado da página."""
        if not self.page:
            return {"status": "error", "message": "Navegador não inicializado. Chame initialize() primeiro.", "prompt": prompt}
        try:
            is_valid = await self.page.validate(prompt)
            logger.info(f"Validação '{prompt}': {is_valid}")
            return {"status": "success", "is_valid": is_valid, "prompt": prompt}
        except Exception as e:
            logger.error(f"Erro ao validar '{prompt}': {e}")
            return {"status": "error", "message": str(e), "prompt": prompt}

    async def run_task(self, prompt: str) -> Dict[str, Any]:
        """Executa uma tarefa complexa multi-etapas."""
        if not self.skyvern_instance:
            return {"status": "error", "message": "Skyvern não inicializado. Chame initialize() primeiro.", "prompt": prompt}
        try:
            task_result = await self.skyvern_instance.run_task(prompt=prompt)
            logger.info(f"Tarefa '{prompt}' executada com sucesso.")
            return {"status": "success", "result": task_result, "prompt": prompt}
        except Exception as e:
            logger.error(f"Erro ao executar tarefa '{prompt}': {e}")
            return {"status": "error", "message": str(e), "prompt": prompt}

    async def close_browser(self):
        """Fecha o navegador."""
        if self.browser:
            await self.browser.close()
            logger.info("Navegador Skyvern fechado.")
        self.page = None
        self.browser = None

# Exemplo de uso (apenas para teste direto do script)
async def main():
    # Configure sua API Key do Skyvern ou use o modo local
    # os.environ["SKYVERN_API_KEY"] = "YOUR_SKYVERN_API_KEY"
    # os.environ["SKYVERN_BASE_URL"] = "http://localhost:8000" # Se estiver rodando localmente

    automator = SkyvernBrowserAutomator()
    try:
        await automator.initialize()
        
        # Exemplo de navegação e ação
        await automator.go_to_page("https://www.google.com")
        await automator.act("Type 'inteligencia artificial' into the search bar and press enter")

        # Exemplo de extração de dados
        search_results = await automator.extract("Extract the titles and links of the first 3 search results", 
                                                 schema={"results": [{"title": "string", "link": "string"}]})
        print("\n--- Resultados da Pesquisa ---")
        print(search_results)

        # Exemplo de validação
        is_google_page = await automator.validate("Check if this is the Google search results page")
        print(f"\nÉ a página de resultados do Google? {is_google_page['is_valid']}")

        # Exemplo de tarefa complexa (requer Skyvern Cloud ou setup local completo)
        # task_result = await automator.run_task(prompt="Find the top post on hackernews today")
        # print(f"\n--- Resultado da Tarefa ---")
        # print(task_result)

    except Exception as e:
        logger.error(f"Erro no exemplo Skyvern: {e}")
    finally:
        await automator.close_browser()

if __name__ == "__main__":
    # Para rodar o main de teste, descomente a linha abaixo e configure as APIs
    # asyncio.run(main())
    pass
