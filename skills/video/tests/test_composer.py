import unittest
from unittest.mock import patch, MagicMock
from pathlib import Path
import os

from skills.video.composer import VideoComposer

class TestVideoComposer(unittest.TestCase):

    def setUp(self):
        self.composer = VideoComposer()
        self.test_output_dir = Path("./test_outputs")
        self.test_output_dir.mkdir(exist_ok=True)
        self.dummy_video = self.test_output_dir / "dummy_video.mp4"
        self.dummy_audio = self.test_output_dir / "dummy_audio.mp3"
        self.dummy_image = self.test_output_dir / "dummy_image.png"
        
        # Create dummy files
        with open(self.dummy_video, "w") as f: f.write("dummy video content")
        with open(self.dummy_audio, "w") as f: f.write("dummy audio content")
        with open(self.dummy_image, "w") as f: f.write("dummy image content")

    def tearDown(self):
        for f in self.test_output_dir.glob("*"):
            f.unlink()
        self.test_output_dir.rmdir()

    @patch("skills.video.composer.VideoFileClip")
    @patch("skills.video.composer.AudioFileClip")
    @patch("skills.video.composer.ImageClip")
    def test_compose_video_simple(self, MockImageClip, MockAudioFileClip, MockVideoFileClip):
        mock_video_clip = MagicMock()
        mock_audio_clip = MagicMock()
        mock_image_clip = MagicMock()

        MockVideoFileClip.return_value = mock_video_clip
        MockAudioFileClip.return_value = mock_audio_clip
        MockImageClip.return_value = mock_image_clip

        mock_video_clip.set_audio.return_value = mock_video_clip
        mock_video_clip.set_duration.return_value = mock_video_clip
        mock_video_clip.write_videofile.return_value = None

        elements = [
            {"type": "video", "path": str(self.dummy_video), "start": 0, "end": 10},
            {"type": "audio", "path": str(self.dummy_audio), "start": 0, "end": 10},
            {"type": "text", "text": "Hello World", "start": 1, "end": 3, "font_size": 50}
        ]
        output_path = self.test_output_dir / "composed_video.mp4"
        result = self.composer.compose_video(elements, str(output_path))

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["file_path"], str(output_path))
        mock_video_clip.write_videofile.assert_called_once_with(str(output_path), codec="libx264", audio_codec="aac")

    @patch("skills.video.composer.VideoFileClip")
    def test_compose_video_error(self, MockVideoFileClip):
        MockVideoFileClip.side_effect = Exception("File not found")

        elements = [
            {"type": "video", "path": "non_existent.mp4", "start": 0, "end": 10}
        ]
        output_path = self.test_output_dir / "composed_video.mp4"
        result = self.composer.compose_video(elements, str(output_path))

        self.assertEqual(result["status"], "error")
        self.assertIn("Erro ao compor vídeo", result["message"])

if __name__ == '__main__':
    unittest.main()
