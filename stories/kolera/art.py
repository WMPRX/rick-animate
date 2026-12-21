"""Drawn textures for the film: Snow's map, boards, signs and portraits. All original."""
from functools import lru_cache
from math import cos, sin, pi, hypot, atan2
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 4096
FD = Path(__file__).resolve().parents[2] / "engine/fonts/Fredoka.ttf"
SERIF = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
INK = (38, 24, 40)
RECT = dict(  # x, y, w, h from the top left of the atlas
    map=(0, 0, 2048, 2048), street=(2048, 0, 1024, 256), brew=(2048, 256, 1536, 384),
    poster=(3584, 0, 512, 720), board=(2048, 768, 1408, 1024), notice=(3520, 768, 512, 640),
    zero=(0, 2048, 1024, 1024), tablet=(1024, 2048, 1024, 1280), p0=(2048, 2048, 512, 640),
    p1=(2560, 2048, 512, 640), p2=(3072, 2048, 512, 640), s0=(2048, 2720, 1024, 192),
    s1=(2048, 2912, 1024, 192), s2=(2048, 3104, 1024, 192), books=(0, 3072, 1024, 512),
    rug=(0, 3584, 1024, 512), letter=(1024, 3328, 512, 640), dial=(1536, 3328, 512, 512))


def uv(name, u, v):
    x, y, w, h = RECT[name]
    return (x + 2 + u * (w - 4)) / S, 1 - (y + 2 + (1 - v) * (h - 4)) / S


def font(size, serif=False):
    if serif and Path(SERIF).exists():
        return ImageFont.truetype(SERIF, size)
    f = ImageFont.truetype(str(FD), size)
    f.set_variation_by_name("Bold")
    return f


def grain(w, h, base, amp=14, seed=1, soft=9):
    r = np.random.default_rng(seed)
    a = np.zeros((h, w))
    for s, g in ((soft * 5, .6), (soft, .3), (2, .1)):
        n = Image.fromarray((r.random((h // s + 2, w // s + 2)) * 255).astype("u1")).resize((w, h), 3)
        a += (np.asarray(n, float) / 255 - .5) * g
    im = np.asarray(base, float)[None, None] + a[:, :, None] * amp * 4
    return Image.fromarray(np.clip(im, 0, 255).astype("u1"))


def text(d, xy, s, size, fill, serif=True, anchor="mm", **k):
    if serif:
        return d.text(xy, s, font=font(size, serif), fill=fill, anchor=anchor, **k)
    from engine.export import draw_text
    draw_text(d, xy, s, font(size), fill, k.get("stroke_width", 0), k.get("stroke_fill"), anchor)


ROT = -.20
def m2p(x, y):
    """Street frame to map pixels. The pump is the origin."""
    c, s = cos(ROT), sin(ROT)
    return 1024 + c * x - s * y, 1024 + s * x + c * y


XS = [-1650, -1230, -800, -400, 78, 470, 860, 1290, 1700]
YS = [-1650, -1260, -830, -420, 0, 400, 800, 1220, 1650]
WX = [60, 66, 74, 62, 76, 62, 84, 60, 60]
WY = [60, 66, 62, 66, 128, 62, 78, 60, 60]


@lru_cache(None)
def deaths():
    """Bars stacked against street frontages. Rows: map u, v, frontage angle, count."""
    r = np.random.default_rng(1854)
    out = []
    for j, y in enumerate(YS):
        for i in range(len(XS) - 1):
            for x in np.arange(XS[i] + 70, XS[i + 1] - 60, 62):
                for s in (-1, 1):
                    yy = y + s * (WY[j] / 2 + 12)
                    d = hypot(x * .86, yy)
                    n = 8.5 * np.exp(-(d / 300) ** 1.5) * r.uniform(.6, 1.2) + (r.random() < .07)
                    if d > 95 and round(n) > 0:
                        out.append((x, yy, 0 if s > 0 else pi, int(round(n))))
    for i, x in enumerate(XS):
        for j in range(len(YS) - 1):
            for y in np.arange(YS[j] + 95, YS[j + 1] - 80, 62):
                for s in (-1, 1):
                    xx = x + s * (WX[i] / 2 + 12)
                    d = hypot(xx, y)
                    n = 7.5 * np.exp(-(d / 290) ** 1.5) * r.uniform(.6, 1.2) + (r.random() < .07)
                    if round(n) > 0:
                        out.append((xx, y, -pi / 2 if s > 0 else pi / 2, int(round(n))))
    rows = []
    for x, y, a, n in out:
        px, py = m2p(x, y)
        if 90 < px < 1958 and 90 < py < 1958:
            rows.append((px / 2048, 1 - py / 2048, a + ROT, n))
    return np.array(rows)


def draw_map():
    w = 2048
    im = grain(w, w, (238, 219, 176), 9, 3, 16)
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(7)
    for i in range(len(XS) - 1):
        for j in range(len(YS) - 1):
            x0, x1 = XS[i] + WX[i] / 2, XS[i + 1] - WX[i + 1] / 2
            y0, y1 = YS[j] + WY[j] / 2, YS[j + 1] - WY[j + 1] / 2
            c = np.array([(222, 186, 134), (214, 176, 128), (226, 196, 150), (205, 178, 140)][(i * 3 + j) % 4])
            park = (i, j) == (2, 6)
            if park:
                c = np.array((170, 186, 128))
            d.polygon([m2p(*p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], tuple(c), INK, 7)
            if park:
                d.ellipse([*np.add(m2p((x0 + x1) / 2, (y0 + y1) / 2), -70), *np.add(m2p((x0 + x1) / 2, (y0 + y1) / 2), 70)], (150, 168, 112), INK, 4)
                continue
            m = .30 * (y1 - y0)
            for a, b in ((y0, y0 + m), (y1 - m, y1)):
                x = x0
                while x < x1 - 40:
                    x += r.uniform(38, 74)
                    if x < x1 - 20:
                        d.line([m2p(x, a), m2p(x, b)], (128, 92, 74), 3)
            for y in (y0 + m, y1 - m):
                d.line([m2p(x0, y), m2p(x1, y)], (128, 92, 74), 4)
    def street(s, x, y, size, ang=0):
        f = font(size, True)
        b = f.getbbox(s)
        t = Image.new("RGBA", (b[2] + 20, b[3] + 20))
        ImageDraw.Draw(t).text((10, 6), s, font=f, fill=INK + (255,))
        t = t.rotate(np.degrees(-ROT) + ang, expand=True, resample=3)
        px, py = m2p(x, y)
        im.paste(t, (int(px - t.width / 2), int(py - t.height / 2)), t)
    street("B R O A D", -560, 0, 74); street("S T R E E T", 700, 0, 74)
    for s, x, y in (("NOEL STREET", -120, -830), ("SILVER STREET", -600, 400), ("PETER STREET", 660, 400), ("BREWER STREET", 60, 800), ("PORTLAND ST.", 640, -420), ("MARLBOROUGH ST.", -620, -420)):
        street(s, x, y, 38)
    for s, x, y in (("CAMBRIDGE ST.", 78, 205), ("POLAND STREET", -400, -625), ("BERWICK STREET", 470, -620), ("WARDOUR ST.", 860, 180), ("MARSHALL ST.", -800, 190)):
        street(s, x, y, 38, 90)
    for x, y in ((-930, -850), (560, 830), (-820, 830), (900, -520)):
        px, py = m2p(x, y)
        d.ellipse([px - 17, py - 17, px + 17, py + 17], (92, 130, 160), INK, 5)
    px, py = m2p(0, 0)
    d.ellipse([px - 50, py - 50, px + 50, py + 50], (250, 240, 214), INK, 9)
    d.ellipse([px - 26, py - 26, px + 26, py + 26], (196, 44, 48), INK, 6)
    f = Image.new("L", (w, w)); fd = ImageDraw.Draw(f)     # folds and a worn border
    for x in (683, 1365):
        fd.line([(x, 0), (x, w)], 90, 9); fd.line([(0, x), (w, x)], 90, 9)
    im.paste((150, 116, 86), (0, 0), f.filter(ImageFilter.GaussianBlur(5)))
    d.rectangle([28, 28, w - 28, w - 28], outline=INK, width=9)
    d.rectangle([48, 48, w - 48, w - 48], outline=INK, width=3)
    d.rectangle([70, 1800, 720, 1978], (240, 224, 184), INK, 7)
    text(d, (395, 1862), "SOHO, LONDRA", 74, INK); text(d, (395, 1932), "KOLERA  1854", 56, (170, 40, 46))
    return im


def chalkboard(w, h, seed):
    im = grain(w, h, (42, 74, 66), 9, seed, 30)
    s = Image.new("L", (w, h)); d = ImageDraw.Draw(s); r = np.random.default_rng(seed)
    for _ in range(26):
        x, y = r.uniform(0, w), r.uniform(0, h)
        d.line([(x, y), (x + r.uniform(90, 330), y + r.uniform(-50, 50))], 40, int(r.uniform(18, 60)))
    im.paste((196, 214, 200), (0, 0), s.filter(ImageFilter.GaussianBlur(22)))
    return im


CH = (240, 240, 226)
def cloud(d, x, y, s, fill=None, line=CH, w=9):
    c = [(-1.1, .1, .55), (-.45, -.35, .65), (.35, -.4, .7), (1.05, .05, .55), (.35, .3, .6), (-.45, .3, .6)]
    for a, b, q in c:
        d.ellipse([x + (a - q) * s - w, y + (b - q) * s - w, x + (a + q) * s + w, y + (b + q) * s + w], line)
    for a, b, q in c:
        d.ellipse([x + (a - q) * s, y + (b - q) * s, x + (a + q) * s, y + (b + q) * s], fill)


def skull(d, x, y, s, line=CH, bg=(42, 74, 66)):
    d.ellipse([x - s, y - s, x + s, y + .75 * s], line)
    d.rectangle([x - .5 * s, y + .4 * s, x + .5 * s, y + 1.15 * s], line)
    for a in (-1, 1):
        d.ellipse([x + a * .42 * s - .27 * s, y - .3 * s, x + a * .42 * s + .27 * s, y + .28 * s], bg)
        d.line([(x + a * .17 * s, y + .75 * s), (x + a * .17 * s, y + 1.15 * s)], bg, 7)
    d.polygon([(x, y + .28 * s), (x - .12 * s, y + .52 * s), (x + .12 * s, y + .52 * s)], bg)


def board():
    w, h = 1408, 1024
    im = chalkboard(w, h, 4); d = ImageDraw.Draw(im)
    text(d, (w / 2, 112), "KÖTÜ HAVA = HASTALIK", 124, CH, False)
    d.line([(150, 196), (w - 150, 190)], CH, 9)
    cloud(d, 330, 470, 150, (128, 156, 66))
    for a in (-1, 1):
        d.ellipse([330 + a * 55 - 15, 440, 330 + a * 55 + 15, 484], INK)
        d.line([(330 + a * 88, 402), (330 + a * 32, 426)], INK, 11)
    d.arc([285, 498, 375, 566], 190, 350, INK, 11)
    def arrow(x, y, l):
        d.line([(x, y), (x + l, y)], CH, 15)
        d.polygon([(x + l + 34, y), (x + l - 14, y - 34), (x + l - 14, y + 34)], CH)
    arrow(596, 470, 66)
    pts = [(850, 330), (838, 430), (752, 540), (770, 590), (840, 596), (846, 660)]
    d.line(pts, CH, 17, "curve"); d.arc([782, 536, 840, 590], 40, 250, CH, 10)
    arrow(920, 470, 66)
    skull(d, 1180, 440, 128)
    text(d, (330, 742), "MİASMA", 76, (222, 208, 110), False); text(d, (800, 742), "BURUN", 76, CH, False); text(d, (1180, 742), "ÖLÜM", 76, (240, 120, 104), False)
    for i, s in enumerate(("koku varsa", "nefes alma", "tütsü yak!")):
        text(d, (300 + i * 400, 884), s.replace("∴ ", ""), 62, (190, 210, 196), False)
    return im


def zero():
    w = 1024; im = chalkboard(w, w, 9); d = ImageDraw.Draw(im)
    text(d, (w / 2, 170), "HASTA İŞÇİ", 158, CH, False)
    d.line([(130, 282), (w - 130, 276)], CH, 11)
    text(d, (w / 2, 640), "0", 640, (250, 214, 92), False)
    return im


def tablet():
    w, h = 1024, 1280
    im = grain(w, h, (158, 150, 158), 16, 12, 12); d = ImageDraw.Draw(im)
    d.rectangle([44, 44, w - 44, h - 44], outline=(92, 84, 98), width=16)
    dk = (72, 62, 80)
    for off, c in ((5, (206, 200, 206)), (0, dk)):
        text(d, (w / 2 + off, 230 + off), "MİASMA", 196, c); text(d, (w / 2 + off, 420 + off), "TEORİSİ", 178, c)
    cloud(d, w / 2, 800, 190, (138, 130, 140), dk, 13)
    for a in (-1, 1):
        d.ellipse([w / 2 + a * 70 - 19, 765, w / 2 + a * 70 + 19, 820], dk)
        d.line([(w / 2 + a * 112, 716), (w / 2 + a * 40, 748)], dk, 15)
    d.arc([w / 2 - 60, 842, w / 2 + 60, 930], 190, 350, dk, 15)
    text(d, (w / 2, 1140), "ASLA YANILMAZ", 88, dk)
    return im


def plate(w, h, s, bg, fg, sub=None, size=None, border=None, seed=2):
    im = grain(w, h, bg, 6, seed, 14); d = ImageDraw.Draw(im)
    b = border or fg
    d.rounded_rectangle([14, 14, w - 15, h - 15], 26, outline=b, width=11)
    size = size or int(h * .56)
    while font(size, True).getlength(s) > w * .88:
        size -= 4
    text(d, (w / 2, h * (.40 if sub else .5)), s, size, fg)
    if sub:
        text(d, (w / 2, h * .76), sub, int(size * .44), fg)
    return im


def poster():
    w, h = 512, 720
    im = grain(w, h, (240, 222, 172), 9, 5); d = ImageDraw.Draw(im)
    d.rectangle([18, 18, w - 18, h - 18], outline=INK, width=8)
    text(d, (w / 2, 110), "KOLERA!", 112, (178, 34, 42))
    skull(d, w / 2, 300, 100, INK, (240, 222, 172))
    text(d, (w / 2, 500), "KÖTÜ HAVADAN", 54, INK); text(d, (w / 2, 566), "UZAK DURUN", 60, INK)
    text(d, (w / 2, 652), "1854", 58, INK)
    return im


def notice():
    w, h = 512, 640
    im = grain(w, h, (232, 222, 202), 9, 8); d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], outline=INK, width=16)
    d.rectangle([w / 2 - 34, 90, w / 2 + 34, 430], INK); d.rectangle([w / 2 - 120, 176, w / 2 + 120, 240], INK)
    text(d, (w / 2, 530), "YAS EVİ", 92, INK)
    return im


def portrait(i):
    w, h = 512, 640
    im = grain(w, h, [(70, 92, 88), (112, 62, 60), (74, 72, 104)][i], 14, 20 + i); d = ImageDraw.Draw(im)
    coat = [(48, 44, 70), (40, 62, 60), (96, 40, 52)][i]
    d.ellipse([70, 420, w - 70, 860], coat, INK, 10)
    d.polygon([(w / 2 - 60, 432), (w / 2 + 60, 432), (w / 2, 560)], (246, 240, 226), INK)
    d.ellipse([130, 130, w - 130, 430], (244, 226, 200), INK, 12)
    if i == 0:
        d.chord([112, 60, w - 112, 330], 180, 360, (226, 222, 224), INK, 10)
    if i == 1:
        d.rectangle([150, 20, w - 150, 170], (40, 34, 48), INK, 8); d.rectangle([100, 160, w - 100, 190], (40, 34, 48))
    for a in (-1, 1):
        x = w / 2 + a * 56
        d.ellipse([x - 13, 262, x + 13, 292], INK); d.line([(x - 30, 236 - a * 6), (x + 30, 236 + a * 6)], INK, 12)
        d.ellipse([w / 2 + a * 48 - 58, 326, w / 2 + a * 48 + 58, 366], [(226, 222, 224), (90, 56, 48), (60, 50, 62)][i], INK, 6)
    d.rectangle([8, 8, w - 8, h - 8], outline=(206, 156, 62), width=30)
    d.rectangle([38, 38, w - 38, h - 38], outline=INK, width=6)
    return im


def books():
    w, h = 1024, 512
    im = Image.new("RGB", (w, h), (46, 28, 36)); d = ImageDraw.Draw(im); r = np.random.default_rng(3)
    cs = [(150, 48, 52), (40, 92, 96), (196, 142, 62), (70, 58, 110), (96, 110, 62), (214, 196, 156), (120, 66, 44)]
    for row in range(2):
        x, y1 = 6, 246 + row * 256
        while x < w - 30:
            b = int(r.uniform(22, 52)); hh = int(r.uniform(160, 222)); c = cs[r.integers(len(cs))]
            d.rectangle([x, y1 - hh, x + b, y1], c, INK, 4)
            for y in (y1 - hh + 24, y1 - hh + 36, y1 - 34):
                d.line([(x + 5, y), (x + b - 5, y)], (232, 196, 108), 4)
            x += b + (0 if r.random() < .86 else 26)
        d.rectangle([0, y1, w, y1 + 10], (112, 66, 48))
    return im


def rug():
    w, h = 1024, 512
    im = grain(w, h, (142, 40, 50), 8, 6); d = ImageDraw.Draw(im)
    for k, c in ((14, (224, 172, 84)), (40, (44, 46, 86)), (74, (224, 172, 84))):
        d.rectangle([k, k, w - k, h - k], outline=c, width=12)
    for i in range(5):
        x = 170 + i * 171
        d.polygon([(x, 150), (x + 74, 256), (x, 362), (x - 74, 256)], (224, 172, 84), INK, 5)
        d.polygon([(x, 196), (x + 42, 256), (x, 316), (x - 42, 256)], (44, 46, 86))
    return im


def letter():
    im = grain(512, 640, (242, 230, 196), 8, 11); d = ImageDraw.Draw(im); r = np.random.default_rng(2)
    for y in range(80, 580, 38):
        x = 50
        while x < 440:
            l = r.uniform(18, 70); d.line([(x, y + r.uniform(-3, 3)), (min(460, x + l), y + r.uniform(-3, 3))], (70, 56, 80), 6); x += l + 14
    return im


def dial():
    im = grain(512, 512, (246, 236, 208), 4, 13); d = ImageDraw.Draw(im)
    d.ellipse([20, 20, 492, 492], outline=INK, width=20)
    for i in range(12):
        a = i * pi / 6
        d.line([(256 + 200 * sin(a), 256 - 200 * cos(a)), (256 + 164 * sin(a), 256 - 164 * cos(a))], INK, 15)
    return im


@lru_cache(None)
def atlas():
    cache = Path(__file__).parent / ".cache/atlas.png"
    if cache.exists() and cache.stat().st_mtime > Path(__file__).stat().st_mtime:
        return np.asarray(Image.open(cache).convert("RGB"))
    a = Image.new("RGB", (S, S), (120, 100, 90))
    put = lambda n, im: a.paste(im, RECT[n][:2])
    put("map", draw_map()); put("board", board()); put("zero", zero()); put("tablet", tablet())
    put("street", plate(1024, 256, "BROAD STREET", (240, 234, 214), INK, border=INK))
    put("brew", plate(1536, 384, "LION BREWERY", (26, 66, 60), (250, 202, 94), "BİRA İMALATHANESİ"))
    put("poster", poster()); put("notice", notice())
    for i in range(3):
        put(f"p{i}", portrait(i))
    for i, (s, c, f) in enumerate((("FIRIN", (116, 36, 44), (250, 222, 160)), ("ECZANE", (28, 84, 92), (246, 236, 206)), ("TERZİ", (66, 50, 98), (250, 214, 130)))):
        put(f"s{i}", plate(1024, 192, s, c, f, seed=30 + i, size=124))
    put("books", books()); put("rug", rug()); put("letter", letter()); put("dial", dial())
    cache.parent.mkdir(exist_ok=True); tmp = cache.with_suffix(f".{np.random.default_rng().integers(1e9)}.png")
    a.save(tmp, compress_level=1); tmp.replace(cache)
    return np.asarray(a)


if __name__ == "__main__":
    a = atlas(); print(a.shape, len(deaths()), deaths()[:, 3].sum())
    Image.fromarray(a).resize((1400, 1400), 1).save("/tmp/claude-0/s/530648474426/scratchpad/atlas.jpg")
