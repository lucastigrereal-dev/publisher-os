import unittest
from skills.transcribe.transcriber import Transcriber

class TestTranscriber(unittest.TestCase):
    def setUp(self):
        self.tr = Transcriber(model_size="tiny")

    def test_initialization(self):
        self.assertEqual(self.tr.model_size, "tiny")
        self.assertIsNone(self.tr.model)

if __name__ == "__main__":
    unittest.main()
