import unittest
import json
from unittest.mock import patch, MagicMock
from skills.chapter_generator.chapter_generator import ChapterGenerator

class TestChapterGenerator(unittest.TestCase):

    def setUp(self):
        self.generator = ChapterGenerator(model="mock-model")
        self.transcription_segments = [
            {"start": 0.0, "end": 15.0, "text": "Bem-vindos ao nosso canal! Hoje vamos explorar o fascinante mundo da inteligência artificial."},
            {"start": 16.0, "end": 45.0, "text": "A IA está transformando indústrias, desde a automação de tarefas até a criação de arte e música."},
            {"start": 46.0, "end": 75.0, "text": "Discutiremos os avanços recentes em modelos de linguagem como GPT-4 e como eles estão impactando a comunicação."},
            {"start": 76.0, "end": 105.0, "text": "Também abordaremos os desafios éticos e a importância da IA responsável para o futuro da sociedade."},
            {"start": 106.0, "end": 135.0, "text": "Veremos aplicações práticas da IA no dia a dia, como assistentes virtuais e sistemas de recomendação."},
            {"start": 136.0, "end": 165.0, "text": "E, claro, não podemos esquecer o papel da IA na otimização de processos e na tomada de decisões estratégicas."},
            {"start": 166.0, "end": 195.0, "text": "Concluindo, a IA é uma ferramenta poderosa que, se usada corretamente, pode trazer benefícios incríveis para a humanidade."},
            {"start": 196.0, "end": 210.0, "text": "Não se esqueça de curtir, compartilhar e se inscrever para mais conteúdo sobre tecnologia e inovação!"}
        ]
        self.video_duration = 210 # 3 minutos e 30 segundos

    @patch("skills.chapter_generator.chapter_generator.litellm.completion")
    def test_generate_chapters_success(self, mock_completion):
        mock_completion.return_value = MagicMock(
            choices=[MagicMock(message=MagicMock(content=json.dumps({
                "chapters": [
                    {"time": "00:00", "title": "Introdução à IA"},
                    {"time": "00:46", "title": "Avanços em LLMs"},
                    {"time": "01:46", "title": "Aplicações Práticas"},
                    {"time": "03:16", "title": "Conclusão e Chamada para Ação"}
                ]
            }))]
        )

        result = self.generator.generate_chapters(self.transcription_segments, self.video_duration)
        self.assertEqual(result["status"], "success")
        self.assertIn("00:00 Introdução à IA", result["chapters_text"])
        self.assertIn("03:16 Conclusão e Chamada para Ação", result["chapters_text"])

    @patch("skills.chapter_generator.chapter_generator.litellm.completion")
    def test_generate_chapters_llm_failure_fallback(self, mock_completion):
        mock_completion.side_effect = Exception("LLM connection error")

        result = self.generator.generate_chapters(self.transcription_segments, self.video_duration)
        self.assertEqual(result["status"], "success") # Fallback ainda é um sucesso funcional
        self.assertIn("00:00 Introdução", result["chapters_text"])
        # Verifica se o fallback gerou um número razoável de capítulos
        self.assertGreaterEqual(len(result["chapters"]), 5)

    def test_format_time(self):
        self.assertEqual(self.generator._format_time(0), "00:00")
        self.assertEqual(self.generator._format_time(59), "00:59")
        self.assertEqual(self.generator._format_time(60), "01:00")
        self.assertEqual(self.generator._format_time(3599), "59:59")
        self.assertEqual(self.generator._format_time(3600), "01:00:00")
        self.assertEqual(self.generator._format_time(3661), "01:01:01")

    def test_format_chapters_for_youtube(self):
        chapters = [
            {"time": "00:00", "title": "Intro"},
            {"time": "00:30", "title": "Topic 1"},
            {"time": "01:00", "title": "Topic 2"}
        ]
        formatted = self.generator._format_chapters_for_youtube(chapters)
        self.assertIn("00:00 Intro", formatted)
        self.assertIn("00:30 Topic 1", formatted)
        self.assertIn("01:00 Topic 2", formatted)

        # Teste com capítulos fora de ordem e sem 00:00
        chapters_unordered = [
            {"time": "00:30", "title": "Topic 1"},
            {"time": "00:00", "title": "Intro"},
            {"time": "01:00", "title": "Topic 2"}
        ]
        formatted_unordered = self.generator._format_chapters_for_youtube(chapters_unordered)
        self.assertEqual(formatted_unordered.splitlines()[0], "00:00 Intro")
        self.assertEqual(formatted_unordered.splitlines()[1], "00:30 Topic 1")

        chapters_no_zero = [
            {"time": "00:30", "title": "Topic 1"},
            {"time": "01:00", "title": "Topic 2"}
        ]
        formatted_no_zero = self.generator._format_chapters_for_youtube(chapters_no_zero)
        self.assertEqual(formatted_no_zero.splitlines()[0], "00:00 Introdução")

if __name__ == "__main__":
    unittest.main()
