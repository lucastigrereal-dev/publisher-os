import unittest
from unittest.mock import patch, AsyncMock, MagicMock
import os
import asyncio

from skills.skyvern_browser_automation.browser_automator import SkyvernBrowserAutomator

class TestSkyvernBrowserAutomator(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        # Mock de variáveis de ambiente para evitar erros de chave API real
        os.environ["SKYVERN_API_KEY"] = "mock_skyvern_key"
        os.environ["SKYVERN_BASE_URL"] = "http://localhost:8000"

    @patch("skills.skyvern_browser_automation.browser_automator.Skyvern")
    async def test_initialize_local_success(self, MockSkyvern):
        mock_skyvern_instance = MockSkyvern.local.return_value
        mock_skyvern_instance.launch_cloud_browser.return_value = AsyncMock()
        mock_skyvern_instance.launch_cloud_browser.return_value.get_working_page.return_value = AsyncMock()

        automator = SkyvernBrowserAutomator()
        await automator.initialize()

        MockSkyvern.local.assert_called_once_with(base_url="http://localhost:8000")
        mock_skyvern_instance.launch_cloud_browser.assert_called_once()
        self.assertIsNotNone(automator.page)

    @patch("skills.skyvern_browser_automation.browser_automator.Skyvern")
    async def test_go_to_page_success(self, MockSkyvern):
        mock_page = AsyncMock()
        automator = SkyvernBrowserAutomator()
        automator.page = mock_page # Simula página já inicializada

        url = "https://example.com"
        result = await automator.go_to_page(url)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["url"], url)
        mock_page.goto.assert_called_once_with(url)

    @patch("skills.skyvern_browser_automation.browser_automator.Skyvern")
    async def test_act_success(self, MockSkyvern):
        mock_page = AsyncMock()
        automator = SkyvernBrowserAutomator()
        automator.page = mock_page

        prompt = "Click the login button"
        result = await automator.act(prompt)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["prompt"], prompt)
        mock_page.act.assert_called_once_with(prompt)

    @patch("skills.skyvern_browser_automation.browser_automator.Skyvern")
    async def test_extract_success(self, MockSkyvern):
        mock_page = AsyncMock()
        mock_page.extract.return_value = {"product": "Test", "price": 10.0}
        automator = SkyvernBrowserAutomator()
        automator.page = mock_page

        prompt = "Extract product details"
        schema = {"product": "string", "price": "number"}
        result = await automator.extract(prompt, schema=schema)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["data"], {"product": "Test", "price": 10.0})
        mock_page.extract.assert_called_once_with(prompt, schema=schema)

    @patch("skills.skyvern_browser_automation.browser_automator.Skyvern")
    async def test_run_task_success(self, MockSkyvern):
        mock_skyvern_instance = MockSkyvern.return_value
        mock_skyvern_instance.run_task.return_value = {"task_id": "123", "output": "task completed"}
        automator = SkyvernBrowserAutomator()
        automator.skyvern_instance = mock_skyvern_instance # Simula Skyvern inicializado

        prompt = "Find top post"
        result = await automator.run_task(prompt)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["result"], {"task_id": "123", "output": "task completed"})
        mock_skyvern_instance.run_task.assert_called_once_with(prompt=prompt)

    @patch("skills.skyvern_browser_automation.browser_automator.Skyvern")
    async def test_close_browser_success(self, MockSkyvern):
        mock_browser = AsyncMock()
        automator = SkyvernBrowserAutomator()
        automator.browser = mock_browser

        await automator.close_browser()

        mock_browser.close.assert_called_once()
        self.assertIsNone(automator.page)
        self.assertIsNone(automator.browser)

if __name__ == '__main__':
    unittest.main()
