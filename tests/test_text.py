import unittest

import numpy as np
from PIL import Image, ImageDraw

from engine.export import _font, draw_text


class TurkishText(unittest.TestCase):
    def test_cedilla_sits_under_its_own_s(self):
        font = _font(200)
        for word in ("ış", "aşt", "İŞÇ"):
            i = next(k for k, c in enumerate(word) if c in "şŞ")
            plain = word.replace("ş", "s").replace("Ş", "S")
            ink = []
            for text in (word, plain):
                im = Image.new("L", (900, 500))
                draw_text(ImageDraw.Draw(im), (60, 60), text, font, 255)
                ink.append(np.asarray(im, float))
            mark = np.where((ink[0] - ink[1]) > 80)[1]
            left = 60 + font.getlength(plain[: i + 1]) - font.getlength(plain[i])
            self.assertGreater(len(mark), 100)
            self.assertAlmostEqual(mark.mean(), left + font.getlength(plain[i]) / 2, delta=12)


if __name__ == "__main__":
    unittest.main()
