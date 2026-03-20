import unittest
from unittest.mock import patch, AsyncMock
import os
import asyncio

from skills.gpt_researcher.researcher import GPTResearcherSkill

class TestGPTResearcherSkill(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.skill = GPTResearcherSkill()
        # Mock de variáveis de ambiente para evitar erros de chave API real
        os.environ["OPENAI_API_KEY"] = "mock_openai_key"
        os.environ["TAVILY_API_KEY"] = "mock_tavily_key"

    @patch("skills.gpt_researcher.researcher.GPTResearcher", new_callable=AsyncMock)
    async def test_conduct_research_success(self, MockGPTResearcher):
        mock_researcher_instance = MockGPTResearcher.return_value
        mock_researcher_instance.conduct_research.return_value = "mock research result"
        
        query = "test query"
        result = await self.skill.conduct_research(query)
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["research_result"], "mock research result")
        MockGPTResearcher.assert_called_once_with(query=query, report_type="research_report", report_source="web", mcp_configs=None)
        mock_researcher_instance.conduct_research.assert_called_once()

    @patch("skills.gpt_researcher.researcher.GPTResearcher", new_callable=AsyncMock)
    async def test_write_report_success_string(self, MockGPTResearcher):
        # Se conduct_research já retorna o relatório formatado como string
        research_result = "Final Report Content"
        result = await self.skill.write_report(research_result)
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["report"], "Final Report Content")
        MockGPTResearcher.assert_not_called()

    @patch("skills.gpt_researcher.researcher.GPTResearcher", new_callable=AsyncMock)
    async def test_write_report_success_dict(self, MockGPTResearcher):
        # Se conduct_research retorna um dicionário com a chave 'report'
        research_result = {"report": "Final Report Content from Dict"}
        result = await self.skill.write_report(research_result)
        
        self.assertEqual(result["status"], "success")
        self.assertEqual(result["report"], "Final Report Content from Dict")
        MockGPTResearcher.assert_not_called()

    @patch("skills.gpt_researcher.researcher.GPTResearcher", new_callable=AsyncMock)
    async def test_run_research_pipeline_success(self, MockGPTResearcher):
        mock_researcher_instance = MockGPTResearcher.return_value
        mock_researcher_instance.conduct_research.return_value = "mock raw research data"
        mock_researcher_instance.write_report.return_value = "mock formatted report"

        query = "pipeline test query"
        result = await self.skill.run_research_pipeline(query)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["report"], "mock formatted report")
        self.assertEqual(result["research_result"], "mock raw research data")
        MockGPTResearcher.assert_called_once_with(query=query, report_type="research_report", report_source="web", mcp_configs=None)
        mock_researcher_instance.conduct_research.assert_called_once()
        mock_researcher_instance.write_report.assert_called_once()

    @patch("skills.gpt_researcher.researcher.GPTResearcher", new_callable=AsyncMock)
    async def test_conduct_research_failure(self, MockGPTResearcher):
        mock_researcher_instance = MockGPTResearcher.return_value
        mock_researcher_instance.conduct_research.side_effect = Exception("Network Error")
        
        query = "failing query"
        result = await self.skill.conduct_research(query)
        
        self.assertEqual(result["status"], "error")
        self.assertIn("Network Error", result["message"])

if __name__ == '__main__':
    unittest.main()
