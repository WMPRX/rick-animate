"""Pictures and lettering painted for props. 4 x 4 tiles in a 4096 px atlas."""
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from engine.export import _font

S = 1024
INK = "#24151f"
TILES = {}


def tile(i):
    def keep(fn):
        TILES[i] = fn
        return fn
    return keep


def page(bg, seed=0, amount=10):
    rng = np.random.default_rng(seed)
    n = Image.fromarray(rng.integers(0, 255, (64, 64), "uint8")).resize((S, S), 3).filter(ImageFilter.GaussianBlur(6))
    a = np.asarray(Image.new("RGB", (S, S), bg)).astype(float) + (np.asarray(n)[..., None] - 128.) * amount / 128
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    return im, ImageDraw.Draw(im)


PLAIN = str.maketrans("şŞ", "sS")


def letters(d, xy, s, size, fill=INK, anchor="mm", stroke_width=0, stroke_fill=None):
    """Fredoka drops the cedilla of ş one letter to the right, so it is set by hand."""
    f = _font(size)
    base = s.translate(PLAIN)
    x0, y0 = xy
    box = f.getbbox(base, anchor="ls")
    asc, desc = f.getmetrics()
    x = x0 - {"l": 0, "m": f.getlength(base) / 2, "r": f.getlength(base)}[anchor[0]]
    y = y0 + {"s": 0, "m": (asc - desc) / 2, "a": asc}[anchor[1]]
    hook = f.getbbox("\u00b8", anchor="ls")
    marks = []
    for i, c in enumerate(s):
        if c in "şŞ":
            b = f.getbbox(base[i], anchor="ls")
            left = f.getlength(base[:i + 1]) - f.getlength(base[i])
            marks.append(x + left + (b[0] + b[2]) / 2 - (hook[0] + hook[2]) / 2)
    for w, col in ((stroke_width, stroke_fill), (0, fill)):
        if w or col is fill:
            for q, c in [(x, base)] + [(q, "\u00b8") for q in marks]:
                d.text((q, y), c, font=f, fill=col, anchor="ls", stroke_width=w, stroke_fill=col)


def text(d, xy, s, size, fill=INK, anchor="mm", **k):
    letters(d, xy, s, size, fill, anchor, **k)


def tank_side(d, x, y, s, col, line=INK, w=8, flip=1):
    def P(*pts):
        return [(x + flip * a * s, y + b * s) for a, b in pts]
    d.line(P((.35, -.62), (1.35, -.70)), fill=line, width=int(w + .20 * s))
    d.line(P((.35, -.62), (1.33, -.70)), fill=col, width=max(1, int(.13 * s)))
    d.polygon(P((-.45, -.45), (-.38, -.85), (.25, -.85), (.45, -.45)), fill=col, outline=line, width=w)
    d.polygon(P((-1, -.1), (-.95, -.48), (.8, -.48), (1.05, -.1)), fill=col, outline=line, width=w)
    a, b = P((-1.05, -.15), (1.1, .25))
    d.rounded_rectangle((min(a[0], b[0]), a[1], max(a[0], b[0]), b[1]), .2 * s, fill="#3a3236", outline=line, width=w)
    for i in range(5):
        c = P((-.82 + i * .43, .05))[0]
        r = .13 * s
        d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=col, outline=line, width=max(2, w // 2))


def ghost(d, x, y, s, fill="#fffdf4", line=INK, w=16):
    pts = [(x + s * .62 * cos(a), y - .25 * s + s * .66 * sin(a)) for a in np.linspace(pi, 2 * pi, 40)]
    n = 6
    for i in range(n + 1):
        u = 1 - i / n
        pts.append((x + s * (-.62 + 1.24 * u), y + s * (.80 if i % 2 == 0 else .56)))
    d.polygon(pts, fill=fill)
    d.line(pts + pts[:2], fill=line, width=w, joint="curve")
    for e in (-1, 1):
        d.ellipse((x + e * .23 * s - .10 * s, y - .40 * s, x + e * .23 * s + .10 * s, y - .12 * s), fill=line)
    d.arc((x - .22 * s, y - .18 * s, x + .22 * s, y + .22 * s), 15, 165, fill=line, width=w)


@tile(0)
def sign():
    im, d = page("#e9d9b2", 1)
    for y in (330, 668):
        d.line((0, y, S, y + 6), fill="#8a6a45", width=9)
    text(d, (512, 335), "1944", 400)
    text(d, (512, 730), "FRANSA", 236, "#b0302c")
    return im


@tile(1)
def emblem():
    im, d = page("#2c3f6b", 2)
    d.ellipse((60, 60, 964, 964), fill="#f0c04a", outline=INK, width=22)
    d.ellipse((118, 118, 906, 906), fill="#27386a", outline=INK, width=14)
    ghost(d, 512, 455, 330)
    text(d, (512, 800), "HAYALET ORDU", 100, "#fff6d8", stroke_width=10, stroke_fill=INK)
    return im


def aerial(mono=True):
    im, d = page("#8aa04c", 3, 26)
    rng = np.random.default_rng(4)
    for j in range(9):
        x = rng.uniform(-100, 1000)
        d.polygon([(x, 0), (x + 190, 0), (x + 60, S), (x - 130, S)], fill=["#a6b45c", "#c8b05a", "#7d9446"][j % 3])
    d.line((0, 820, S, 560), fill="#d9c79a", width=52)
    for i in range(70):
        x, y = rng.uniform(0, S), rng.uniform(0, S)
        if abs(y - 820 + x * .254) < 70:
            continue
        r = rng.uniform(12, 26)
        if x < 110 or x > 900 or y < 90:
            d.ellipse((x - r, y - r, x + r, y + r), fill="#3f5c2c")
    for r in range(3):
        for c in range(4):
            x, y = 210 + c * 185 + 34 * (r % 2), 200 + r * 165
            d.rectangle((x - 21, y - 10, x + 75, y + 92), fill="#40502a")
            d.rounded_rectangle((x - 34, y - 48, x + 34, y + 52), 12, fill="#66803c", outline="#1e1a16", width=8)
            d.rectangle((x - 6, y - 90, x + 6, y), fill="#1e1a16")
            d.ellipse((x - 21, y - 18, x + 21, y + 24), fill="#7f9a4c", outline="#1e1a16", width=6)
    if mono:
        im = Image.merge("RGB", [im.convert("L")] * 3)
        im = Image.fromarray(np.clip(np.asarray(im) * np.array([1.03, 1., .90]), 0, 255).astype("uint8"))
        d = ImageDraw.Draw(im)
    return im, d


@tile(2)
def photo():
    im, d = aerial()
    d.rectangle((0, 0, S - 1, S - 1), outline="#f6f1e2", width=52)
    d.ellipse((330, 130, 690, 500), outline="#d3302b", width=24)
    text(d, (512, 905), "ACİL!", 150, "#d3302b", stroke_width=9, stroke_fill="#f6f1e2")
    return im


@tile(3)
def table_map():
    im, d = page("#e8d3a0", 5, 16)
    river = [(690 + 60 * sin(y / 120), y) for y in range(-20, 1060, 30)]
    d.line(river, fill="#2a7ca6", width=74, joint="curve")
    d.line(river, fill="#5fb4d4", width=48, joint="curve")
    for pts in ([(0, 260), (420, 330), (S, 240)], [(180, S), (300, 600), (420, 330)], [(0, 800), (500, 760), (S, 820)]):
        d.line(pts, fill="#a87f4e", width=13, joint="curve")
    for x, y, r in ((150, 140, 60), (250, 120, 45), (860, 560, 70), (930, 640, 50), (110, 560, 52), (520, 930, 60)):
        d.ellipse((x - r, y - r * .8, x + r, y + r * .8), fill="#8fae5c", outline="#55713a", width=7)
    for i in range(0, S, 128):
        d.line((i, 0, i, S), fill="#cbb27c", width=3)
        d.line((0, i, S, i), fill="#cbb27c", width=3)
    d.rectangle((0, 0, S - 1, S - 1), outline=INK, width=16)
    text(d, (845, 110), "KÖPRÜ", 74, "#5a3426")
    text(d, (235, 930), "TARLA", 74, "#5a3426")
    return im


@tile(4)
def dial():
    im, d = page("#f6efdc", 6)
    d.ellipse((20, 20, 1004, 1004), fill="#fbf6e6", outline=INK, width=30)
    for i in range(41):
        a = pi * (1.18 - 1.36 * i / 40)
        r0 = 372 if i % 10 == 0 else 405
        col = "#cf2f2b" if i >= 32 else INK
        d.line((512 + r0 * cos(a), 540 - r0 * sin(a), 512 + 445 * cos(a), 540 - 445 * sin(a)), fill=col, width=18 if i % 10 == 0 else 8)
        if i % 10 == 0:
            text(d, (512 + 296 * cos(a), 540 - 296 * sin(a)), str(i), 118, col)
    text(d, (512, 770), "TON", 170)
    return im


@tile(5)
def painting():
    im, d = page("#9ed4ee", 7)
    d.rectangle((0, 560, S, S), fill="#86b04a")
    d.ellipse((-150, 420, 520, 900), fill="#6f9a3f")
    d.ellipse((740, 90, 900, 250), fill="#ffd95a")
    tank_side(d, 500, 720, 330, "#6d8641", w=14)
    return im


@tile(6)
def secret():
    im, d = page("#d8b77c", 8, 18)
    d.rectangle((90, 90, 934, 934), outline="#8a6238", width=10)
    d.rounded_rectangle((120, 350, 904, 660), 30, outline="#c22a27", width=26)
    text(d, (512, 505), "ÇOK GİZLİ", 134, "#c22a27")
    return im


@tile(7)
def backdrop():
    im, d = page("#8fd0ef", 9)
    for x, y, r in ((210, 190, 90), (330, 170, 110), (450, 210, 80), (760, 280, 80), (850, 260, 100)):
        d.ellipse((x - r * 1.4, y - r * .6, x + r * 1.4, y + r * .6), fill="#fffdf6")
    d.ellipse((-200, 520, 700, 1150), fill="#7fae4b")
    d.ellipse((400, 560, 1300, 1200), fill="#94bd55")
    for i, (x, y, s) in enumerate(((250, 610, 90), (520, 640, 110), (820, 620, 95), (300, 830, 190), (760, 860, 210))):
        tank_side(d, x, y, s, "#667f3d", w=8 if s < 150 else 13)
    return im


@tile(8)
def note():
    im, d = page("#f7f0d8", 10)
    for y in range(170, 1000, 105):
        d.line((0, y, S, y), fill="#a9c2da", width=5)
    text(d, (512, 215), "TELSİZ:", 150)
    text(d, (512, 480), "30.000", 270, "#c22a27")
    text(d, (512, 735), "ASKER", 210)
    text(d, (512, 910), "GELİYOR!!!", 130, "#c22a27")
    return im


@tile(9)
def crate():
    im, d = page("#c99a5c", 11, 22)
    for y in (255, 512, 768):
        d.line((0, y, S, y), fill="#6e4a2b", width=12)
    text(d, (512, 200), "TANK", 260)
    text(d, (512, 470), "1 ADET", 190)
    text(d, (512, 740), "ŞİŞİRİNİZ", 190, "#b0302c")
    return im


@tile(10)
def village():
    im, d = page("#f4ecd6", 12)
    d.rectangle((0, 0, S - 1, S - 1), outline="#b0302c", width=60)
    text(d, (512, 512), "KÖPRÜ", 270)
    return im


@tile(11)
def crowd_sign():
    im, d = page("#f3e6c2", 13)
    d.rectangle((0, 0, S - 1, S - 1), outline=INK, width=34)
    text(d, (512, 420), "1.100", 390, "#b0302c")
    text(d, (512, 760), "KİŞİ", 250)
    return im


@tile(12)
def record():
    im = Image.new("RGB", (S, S), "#1c1920")
    d = ImageDraw.Draw(im)
    for r in range(500, 200, -16):
        d.ellipse((512 - r, 512 - r, 512 + r, 512 + r), outline="#3a3642", width=4)
    d.pieslice((22, 22, 1002, 1002), 28, 48, fill="#4b4656")
    d.pieslice((22, 22, 1002, 1002), 208, 228, fill="#4b4656")
    d.ellipse((312, 312, 712, 712), fill="#e2b13c", outline=INK, width=10)
    text(d, (512, 420), "TANK", 104)
    text(d, (512, 600), "SESİ", 104, "#b0302c")
    d.ellipse((490, 490, 534, 534), fill="#17131a")
    return im


@tile(13)
def radio():
    im, d = page("#4b5c3c", 14)
    d.rounded_rectangle((50, 60, 974, 470), 40, fill="#f3dc96", outline=INK, width=18)
    for i in range(25):
        x = 110 + i * 33
        d.line((x, 180 if i % 4 else 130, x, 300), fill=INK, width=9)
    d.line((585, 100, 585, 430), fill="#d3302b", width=16)
    for j, x in enumerate((180, 400, 620, 840)):
        d.ellipse((x - 85, 580, x + 85, 750), fill="#241f26", outline=INK, width=10)
        a = [2.2, .8, 1.4, 2.7][j]
        d.line((x, 665, x + 66 * cos(a), 665 - 66 * sin(a)), fill="#f3dc96", width=16)
    for i in range(12):
        d.line((130 + i * 68, 820, 130 + i * 68, 960), fill="#20261a", width=26)
    return im


@tile(14)
def wall_map():
    im, d = page("#e5d5ab", 15, 20)
    d.polygon([(60, 180), (300, 110), (420, 190), (700, 120), (960, 260), (930, 640), (780, 930), (420, 900), (300, 960), (120, 760), (190, 520)], fill="#bcca84", outline="#7d6a44", width=10)
    for pts in ([(300, 110), (420, 420), (380, 900)], [(700, 120), (640, 480), (780, 930)]):
        d.line(pts, fill="#4a9cc0", width=16, joint="curve")
    d.line([(150, 640), (380, 560), (600, 640), (930, 560)], fill="#c22a27", width=20, joint="curve")
    for x, y in ((250, 460), (470, 440), (700, 470), (840, 420)):
        d.polygon([(x, y + 80), (x - 34, y), (x + 34, y)], fill="#c22a27")
    text(d, (520, 300), "FRANSA", 120, "#6a4a2c")
    return im


@tile(15)
def letter():
    im, d = page("#fbf4de", 16)
    text(d, (512, 170), "Sevgili anne,", 118)
    text(d, (512, 400), "Eve", 220)
    text(d, (512, 640), "dönüyorum!", 178, "#b0302c")
    d.polygon([(512, 900), (440, 820), (460, 775), (512, 800), (564, 775), (584, 820)], fill="#d3302b")
    return im


@lru_cache(1)
def atlas():
    big = Image.new("RGB", (4 * S, 4 * S))
    for i, fn in TILES.items():
        big.paste(fn(), (i % 4 * S, i // 4 * S))
    return np.asarray(big)


if __name__ == "__main__":
    import sys
    Image.fromarray(atlas()).resize((1600, 1600)).save(sys.argv[1])
