import unittest
import json
from unittest.mock import patch, MagicMock
from pydantic import BaseModel
from typing import List
from skills.instructor_parser.parser import InstructorParser

class Product(BaseModel):
    name: str
    price: float
    in_stock: bool

class VideoSummary(BaseModel):
    title: str
    main_topics: List[str]
    sentiment: str

class TestInstructorParser(unittest.TestCase):

    def setUp(self):
        self.parser = InstructorParser(model="mock-model")

    @patch("skills.instructor_parser.parser.instructor.from_litellm")
    def test_init_success(self, mock_from_litellm):
        mock_client = MagicMock()
        mock_from_litellm.return_value = mock_client
        
        parser = InstructorParser(model="test-model")
        mock_from_litellm.assert_called_once_with(parser.completion, model="test-model", api_key=parser.api_key, base_url=parser.base_url)
        self.assertEqual(parser.client, mock_client)

    @patch("skills.instructor_parser.parser.InstructorParser.client")
    def test_parse_with_pydantic_success(self, mock_client):
        mock_client.chat.completions.create.return_value = Product(name="Test Product", price=10.99, in_stock=True)

        text_input = "Um produto chamado Test Product custa 10.99 e está em estoque."
        result = self.parser.parse_with_pydantic(text_input, Product)

        self.assertEqual(result["status"], "success")
        self.assertIsInstance(result["parsed_output"], Product)
        self.assertEqual(result["parsed_output"].name, "Test Product")
        self.assertEqual(result["parsed_output"].price, 10.99)
        self.assertTrue(result["parsed_output"].in_stock)

    @patch("skills.instructor_parser.parser.InstructorParser.client")
    def test_parse_with_pydantic_llm_failure(self, mock_client):
        mock_client.chat.completions.create.side_effect = Exception("LLM parsing error")

        text_input = "Texto inválido para parsing."
        result = self.parser.parse_with_pydantic(text_input, VideoSummary)

        self.assertEqual(result["status"], "error")
        self.assertIn("LLM parsing error", result["message"])

    @patch("skills.instructor_parser.parser.InstructorParser.client")
    def test_parse_with_pydantic_custom_prompt(self, mock_client):
        mock_client.chat.completions.create.return_value = VideoSummary(title="IA na Saúde", main_topics=["Diagnóstico", "Tratamento"], sentiment="Positivo")

        text_input = "Um vídeo sobre IA na saúde, com foco em diagnósticos e tratamentos, com tom positivo."
        system_prompt = "Você é um especialista em sumarização de vídeos."
        user_prompt_template = "Sumarize o seguinte vídeo: {text_input}"

        result = self.parser.parse_with_pydantic(
            text_input,
            VideoSummary,
            system_prompt=system_prompt,
            user_prompt_template=user_prompt_template
        )

        self.assertEqual(result["status"], "success")
        self.assertIsInstance(result["parsed_output"], VideoSummary)
        self.assertEqual(result["parsed_output"].title, "IA na Saúde")
        self.assertIn("Diagnóstico", result["parsed_output"].main_topics)
        self.assertEqual(result["parsed_output"].sentiment, "Positivo")

if __name__ == "__main__":
    unittest.main()
