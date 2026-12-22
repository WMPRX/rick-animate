"""Lettered plates and number cards for Scene(art=...). Turkish spelling is drawn with the engine's own text routine."""
import numpy as np
from PIL import Image, ImageDraw

from ..core import V, eye3, tilt
from ..export import _font, draw_text
from .draw import B, card

DIGITS = "0123456789"


class Atlas:
    """Collect pictures, then pass .image to Scene(art=...) and .uv to card().

    a = Atlas(); a.plate("dükkân", "FIRIN", "#74242c", "#fadea0"); a.digits()
    Pictures: a.add("map", pil_image). Everything is packed in rows, so add the tallest pictures first."""

    def __init__(self, size=2048):
        self.size = size
        self.image = np.full((size, size, 3), 120, np.uint8)
        self.rect = {}
        self._x = self._y = self._row = 0

    def add(self, name, im):
        im = im.convert("RGB")
        w, h = im.size
        if name in self.rect:
            raise ValueError(f"{name!r} is already in the atlas")
        if self._x + w > self.size:
            self._x, self._y, self._row = 0, self._y + self._row, 0
        if w > self.size or self._y + h > self.size:
            raise ValueError(f"No room for {name!r}. Use Atlas({self.size * 2}) or smaller pictures")
        self.image[self._y : self._y + h, self._x : self._x + w] = np.asarray(im)
        self.rect[name] = (self._x, self._y, w, h)
        self._x += w
        self._row = max(self._row, h)
        return name

    def plate(self, name, text, paper="#f0ead6", ink="#26182a", w=1024, h=256, border=True):
        im = Image.new("RGB", (w, h), paper)
        d = ImageDraw.Draw(im)
        if border:
            d.rectangle([h * .05, h * .05, w - h * .05, h - h * .05], outline=ink, width=max(2, round(h * .03)))
        size = round(h * .62)
        while size > 8 and _font(size).getlength(text) > w - h * .4:
            size -= 2
        draw_text(d, (w / 2, h / 2), text, _font(size), ink, anchor="mm")
        return self.add(name, im)

    def digits(self, paper="#241a26", ink="#fff6df"):
        """Number cards for counter()."""
        for c in DIGITS:
            im = Image.new("RGB", (160, 240), paper)
            d = ImageDraw.Draw(im)
            draw_text(d, (80, 124), c, _font(212), ink, anchor="mm")
            self.add("digit" + c, im)

    def uv(self, name, u, v):
        x, y, w, h = self.rect[name]
        return (x + 1.5 + u * (w - 3)) / self.size, 1 - (y + 1.5 + (1 - v) * (h - 3)) / self.size


def counter(m, p, atlas, value, places=2, s=1., R=eye3, frame=4):
    """Flip-card counter facing local +Z, p at its centre. A fractional value is caught halfway through the flip."""
    if not 0 <= value < 10**places:
        raise ValueError(f"{places} cards cannot show {value:g}")
    p = np.asarray(p, float)
    now, part = divmod(float(value), 1.)
    a, b = str(int(now)).zfill(places), str(min(int(now) + 1, 10**places - 1)).zfill(places)
    w, h = .62 * s, .93 * s
    B(m, p, (places * w * 1.14 + .24 * s, h + .34 * s, .20 * s), 80, frame, R)
    B(m, p + R @ V(0, 0, .02 * s), (places * w * 1.14 + .06 * s, h + .12 * s, .20 * s), 80, 16, R)
    for i in range(places):
        c = p + R @ V((i - (places - 1) / 2) * w * 1.14, 0, .135 * s)
        turning = part > 0 and a[i] != b[i]
        top, low = (b[i] if turning else a[i]), a[i]
        card(m, c + R @ V(0, h / 4, 0), w, h / 2, atlas.uv, "digit" + top, R, rect=(0, .5, 1, 1))
        card(m, c - R @ V(0, h / 4, 0), w, h / 2, atlas.uv, "digit" + low, R, rect=(0, 0, 1, .5))
        if turning:                                    # the falling half shows the old top, then the new bottom
            ang = part * np.pi
            Q = R @ tilt(ang)
            if part < .5:
                card(m, c + R @ V(0, 0, .012 * s) + Q @ V(0, h / 4, 0), w, h / 2, atlas.uv, "digit" + a[i], Q, rect=(0, .5, 1, 1))
            else:
                Q = R @ tilt(ang - np.pi)
                card(m, c + R @ V(0, 0, .012 * s) + Q @ V(0, -h / 4, 0), w, h / 2, atlas.uv, "digit" + b[i], Q, rect=(0, 0, 1, .5))
        B(m, c + R @ V(0, 0, .02 * s), (w, .018 * s, .02 * s), 80, 16, R)
