import unittest
import numpy as np
from engine.covers import title


class CoverTests(unittest.TestCase):
    def test_no_caption_and_safe_margins(self):
        frame = np.zeros((960, 540, 3), dtype=np.uint8)
        title(frame, {})
        self.assertFalse(frame.any())
        title(frame, {"title": ["Neden", "sürünüyor?"], "top": .10})
        self.assertTrue(frame[96:310].any())
        for region in [frame[:96], frame[:, :36], frame[:, -36:]]:
            self.assertFalse(region.any())

    def test_rejects_bad_title(self):
        for spec in [{"title":["a","b","c"]}, {"title":["A"], "top":1.0}]:
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                title(np.zeros((960, 540, 3), dtype=np.uint8), spec)
