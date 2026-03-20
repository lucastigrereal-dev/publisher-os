import unittest
from unittest.mock import patch, MagicMock
import os
from pathlib import Path
import json

from skills.comfyui_generator.generator import ComfyUIGenerator

class TestComfyUIGenerator(unittest.TestCase):

    def setUp(self):
        self.generator = ComfyUIGenerator()
        self.test_output_dir = Path("./test_outputs")
        self.test_output_dir.mkdir(exist_ok=True)
        self.mock_websocket = MagicMock()
        self.mock_client_id = "test_client_id"

    def tearDown(self):
        for f in self.test_output_dir.glob("*"):
            f.unlink()
        self.test_output_dir.rmdir()

    @patch("skills.comfyui_generator.generator.websocket.create_connection")
    @patch("skills.comfyui_generator.generator.requests.get")
    @patch("skills.comfyui_generator.generator.requests.post")
    def test_generate_image_success(self, mock_post, mock_get, mock_create_connection):
        mock_create_connection.return_value = self.mock_websocket
        self.mock_websocket.recv.side_effect = [
            json.dumps({"type": "status", "data": {"sid": self.mock_client_id}}),
            json.dumps({"type": "executing", "data": {"node": "1"}}),
            json.dumps({"type": "executing", "data": {"node": None}}),
            json.dumps({"type": "progress", "data": {"value": 100, "max": 100}}),
            json.dumps({"type": "executed", "data": {"output": {"images": [{"filename": "test_image.png", "subfolder": "", "type": "output"}]}}})
        ]

        mock_get.return_value.status_code = 200
        mock_get.return_value.content = b"mock_image_data"

        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {"prompt_id": "test_prompt_id"}

        prompt = "a dog wearing a hat"
        output_filename = self.test_output_dir / "generated_image.png"
        result = self.generator.generate_image(prompt, output_filename=str(output_filename))

        self.assertEqual(result["status"], "success")
        self.assertTrue(output_filename.exists())
        self.assertEqual(output_filename.read_bytes(), b"mock_image_data")
        mock_post.assert_called_once()
        mock_get.assert_called_once()
        mock_create_connection.assert_called_once()

    @patch("skills.comfyui_generator.generator.websocket.create_connection")
    @patch("skills.comfyui_generator.generator.requests.post")
    def test_generate_image_failure_post(self, mock_post, mock_create_connection):
        mock_create_connection.return_value = self.mock_websocket
        self.mock_websocket.recv.side_effect = [
            json.dumps({"type": "status", "data": {"sid": self.mock_client_id}}),
        ]
        mock_post.return_value.status_code = 500
        mock_post.return_value.text = "Internal Server Error"

        prompt = "a dog wearing a hat"
        output_filename = self.test_output_dir / "generated_image.png"
        result = self.generator.generate_image(prompt, output_filename=str(output_filename))

        self.assertEqual(result["status"], "error")
        self.assertIn("Falha ao enviar prompt para ComfyUI", result["message"])
        self.assertFalse(output_filename.exists())

    @patch("skills.comfyui_generator.generator.websocket.create_connection")
    @patch("skills.comfyui_generator.generator.requests.post")
    @patch("skills.comfyui_generator.generator.requests.get")
    def test_generate_image_failure_download(self, mock_get, mock_post, mock_create_connection):
        mock_create_connection.return_value = self.mock_websocket
        self.mock_websocket.recv.side_effect = [
            json.dumps({"type": "status", "data": {"sid": self.mock_client_id}}),
            json.dumps({"type": "executing", "data": {"node": "1"}}),
            json.dumps({"type": "executing", "data": {"node": None}}),
            json.dumps({"type": "progress", "data": {"value": 100, "max": 100}}),
            json.dumps({"type": "executed", "data": {"output": {"images": [{"filename": "test_image.png", "subfolder": "", "type": "output"}]}}})
        ]

        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {"prompt_id": "test_prompt_id"}

        mock_get.return_value.status_code = 404

        prompt = "a dog wearing a hat"
        output_filename = self.test_output_dir / "generated_image.png"
        result = self.generator.generate_image(prompt, output_filename=str(output_filename))

        self.assertEqual(result["status"], "error")
        self.assertIn("Falha ao baixar imagem gerada", result["message"])
        self.assertFalse(output_filename.exists())

if __name__ == '__main__':
    unittest.main()
