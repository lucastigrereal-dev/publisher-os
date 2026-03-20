import logging
from typing import Dict, Any, List, Optional
import pandas as pd

# Tentar importar pytrends, se falhar, avisar que a dependência precisa ser instalada
try:
    from pytrends.request import TrendReq
except ImportError:
    logging.warning("A biblioteca pytrends não está instalada. Por favor, instale-a com \"pip install pytrends\".")
    TrendReq = None

logger = logging.getLogger(__name__)

class TrendsDiscovery:
    """Skill para descoberta de tendências usando Google Trends (via PyTrends) e outras APIs."""

    def __init__(self, hl: str = 'pt-BR', tz: int = 180):
        if TrendReq is None:
            raise RuntimeError("PyTrends não está disponível. Por favor, instale a dependência.")
        
        self.pytrends = TrendReq(hl=hl, tz=tz) # hl = host language, tz = timezone offset
        logger.info("📈 TrendsDiscovery inicializado.")

    def get_trending_searches(self, country_code: str = 'BR') -> Dict[str, Any]:
        """Retorna as pesquisas em alta em tempo real para um país específico."""
        logger.info(f"Buscando pesquisas em alta para {country_code}...")
        try:
            df = self.pytrends.trending_searches(pn=country_code)
            if df is not None and not df.empty:
                return {"status": "success", "trends": df.to_dict(orient='records')}
            else:
                return {"status": "success", "trends": [], "message": "Nenhuma pesquisa em alta encontrada."}
        except Exception as e:
            logger.error(f"Erro ao buscar pesquisas em alta: {e}")
            return {"status": "error", "message": str(e)}

    def get_related_queries(self, keyword: str) -> Dict[str, Any]:
        """Retorna queries relacionadas a uma palavra-chave."""
        logger.info(f"Buscando queries relacionadas para '{keyword}'...")
        try:
            self.pytrends.build_payload([keyword], cat=0, timeframe='today 1-H', geo='')
            related_queries = self.pytrends.related_queries()
            
            top_queries = []
            rising_queries = []

            if related_queries and keyword in related_queries:
                if 'top' in related_queries[keyword] and related_queries[keyword]['top'] is not None:
                    top_queries = related_queries[keyword]['top'].to_dict(orient='records')
                if 'rising' in related_queries[keyword] and related_queries[keyword]['rising'] is not None:
                    rising_queries = related_queries[keyword]['rising'].to_dict(orient='records')

            return {"status": "success", "top_queries": top_queries, "rising_queries": rising_queries}
        except Exception as e:
            logger.error(f"Erro ao buscar queries relacionadas: {e}")
            return {"status": "error", "message": str(e)}

    def get_interest_over_time(self, keyword: str, timeframe: str = 'today 3-m', geo: str = '') -> Dict[str, Any]:
        """Retorna o interesse ao longo do tempo para uma palavra-chave."""
        logger.info(f"Buscando interesse ao longo do tempo para '{keyword}'...")
        try:
            self.pytrends.build_payload([keyword], cat=0, timeframe=timeframe, geo=geo)
            interest_df = self.pytrends.interest_over_time()
            if interest_df is not None and not interest_df.empty:
                # Remover a coluna 'isPartial' se existir
                if 'isPartial' in interest_df.columns:
                    interest_df = interest_df.drop(columns=['isPartial'])
                return {"status": "success", "interest_data": interest_df.reset_index().to_dict(orient='records')}
            else:
                return {"status": "success", "interest_data": [], "message": "Nenhum dado de interesse ao longo do tempo encontrado."}
        except Exception as e:
            logger.error(f"Erro ao buscar interesse ao longo do tempo: {e}")
            return {"status": "error", "message": str(e)}

    # TODO: Integrar com YouTube Data API para trending oficial
    async def get_youtube_trending_videos(self) -> Dict[str, Any]:
        """Busca vídeos em alta no YouTube (requer YouTube Data API)."""
        logger.info("Buscando vídeos em alta no YouTube...")
        return {"status": "error", "message": "Integração com YouTube Data API ainda não implementada."}

# Exemplo de uso (apenas para teste direto do script)
async def main():
    trends_skill = TrendsDiscovery()

    print("\n--- Pesquisas em Alta (Brasil) ---")
    trending = trends_skill.get_trending_searches()
    if trending["status"] == "success":
        for trend in trending["trends"]:
            print(f"- {trend['title']}")
    else:
        print(f"Erro: {trending['message']}")

    print("\n--- Queries Relacionadas ('Inteligência Artificial') ---")
    related = trends_skill.get_related_queries("Inteligência Artificial")
    if related["status"] == "success":
        print("Top Queries:")
        for q in related["top_queries"]:
            print(f"- {q['query']} ({q['value']})")
        print("Rising Queries:")
        for q in related["rising_queries"]:
            print(f"- {q['query']} ({q['value']})")
    else:
        print(f"Erro: {related['message']}")

    print("\n--- Interesse ao Longo do Tempo ('Marketing Digital', últimos 3 meses) ---")
    interest = trends_skill.get_interest_over_time("Marketing Digital", timeframe='today 3-m', geo='BR')
    if interest["status"] == "success":
        for data_point in interest["interest_data"]:
            print(f"Data: {data_point['date']}, Interesse: {data_point['Marketing Digital']}")
    else:
        print(f"Erro: {interest['message']}")

if __name__ == "__main__":
    # Para rodar o main de teste, descomente a linha abaixo e configure as APIs
    # asyncio.run(main())
    pass
