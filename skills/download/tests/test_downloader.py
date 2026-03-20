import unittest
from skills.download.downloader import Downloader

class TestDownloader(unittest.TestCase):
    def setUp(self):
        self.dl = Downloader(output_dir="storage/inputs/test")

    def test_get_metadata(self):
        # Teste com uma URL curta do YouTube
        url = "https://www.youtube.com/watch?v=aqz-KE-bpKQ"
        result = self.dl.get_metadata(url)
        self.assertEqual(result["status"], "success")
        self.assertIn("metadata", result)
        self.assertIn("title", result["metadata"])

if __name__ == "__main__":
    unittest.main()
