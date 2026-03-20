import unittest
import os
from unittest.mock import patch, MagicMock
from PIL import Image
from skills.background_remover.remover import BackgroundRemover

class TestBackgroundRemover(unittest.TestCase):

    def setUp(self):
        self.remover = BackgroundRemover()
        self.test_image_path = "test_image.png"
        self.output_image_path = "output_image.png"
        # Criar uma imagem de teste simples
        img = Image.new("RGB", (100, 100), color = 'red')
        img.save(self.test_image_path)

    def tearDown(self):
        if os.path.exists(self.test_image_path):
            os.remove(self.test_image_path)
        if os.path.exists(self.output_image_path):
            os.remove(self.output_image_path)

    @patch("skills.background_remover.remover.remove")
    def test_remove_background_success(self, mock_remove):
        mock_output_image = MagicMock()
        mock_remove.return_value = mock_output_image
        mock_output_image.save.return_value = None

        result = self.remover.remove_background(self.test_image_path, self.output_image_path)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["file_path"], self.output_image_path)
        mock_remove.assert_called_once()
        mock_output_image.save.assert_called_once_with(self.output_image_path)

    @patch("skills.background_remover.remover.remove")
    def test_remove_background_no_output_path(self, mock_remove):
        mock_output_image = MagicMock()
        mock_remove.return_value = mock_output_image
        mock_output_image.save.return_value = None

        result = self.remover.remove_background(self.test_image_path)

        self.assertEqual(result["status"], "success")
        self.assertTrue(result["file_path"].startswith("removed_background_"))
        self.assertTrue(result["file_path"].endswith(".png"))
        mock_remove.assert_called_once()
        mock_output_image.save.assert_called_once()
        # Limpar o arquivo gerado automaticamente
        if os.path.exists(result["file_path"]):
            os.remove(result["file_path"])

    @patch("skills.background_remover.remover.remove")
    def test_remove_background_file_not_found(self, mock_remove):
        result = self.remover.remove_background("non_existent_image.png", self.output_image_path)
        self.assertEqual(result["status"], "error")
        self.assertIn("Arquivo de imagem não encontrado", result["message"])
        mock_remove.assert_not_called()

    @patch("skills.background_remover.remover.remove")
    def test_remove_background_processing_error(self, mock_remove):
        mock_remove.side_effect = Exception("Rembg processing error")

        result = self.remover.remove_background(self.test_image_path, self.output_image_path)

        self.assertEqual(result["status"], "error")
        self.assertIn("Rembg processing error", result["message"])
        mock_remove.assert_called_once()

if __name__ == "__main__":
    unittest.main()
