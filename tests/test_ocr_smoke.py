import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw, ImageFont

from util import Ocr


class OcrSmokeTest(unittest.TestCase):
    def test_recognizes_only_the_requested_crop(self):
        command = os.environ.get("TessartPath") or shutil.which("tesseract")
        self.assertTrue(command, "Install Tesseract or set TessartPath")

        with tempfile.TemporaryDirectory() as directory:
            png = Path(directory) / "ocr-sample.png"
            with Image.new("RGB", (480, 200), "white") as image:
                draw = ImageDraw.Draw(image)
                font = ImageFont.load_default(size=42)
                draw.text((28, 26), "ALPHA 123", font=font, fill="black")
                draw.text((28, 126), "BRAVO 456", font=font, fill="black")
                image.save(png)

            with patch("pytesseract.pytesseract.tesseract_cmd", command):
                top = Ocr(png, {"X": 0, "Y": 0, "w": 480, "h": 100})
                bottom = Ocr(png, {"X": 0, "Y": 100, "w": 480, "h": 100})

        self.assertEqual(" ".join(top.split()), "ALPHA 123")
        self.assertEqual(" ".join(bottom.split()), "BRAVO 456")
