"""Hayalet Ordu look: ink outlines, toon materials, WWII cast, prop atlas.

Imported by scene.py. It extends the engine at run time and leaves the engine files alone.
"""
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import ImageColor

import engine.characters as ch
import engine.characters.presets as presets
import engine.lighting as lighting
import engine.renderer as rend
from engine.core import Mesh, V, align, eye3, lathe, normals, roll, rot, tilt, unit, up

HERE = Path(__file__).parent
STYLES = ("soldier", "german", "peasant", "woman", "artist")
MOODS = ("talk", "grit", "wink", "laugh", "deadpan")
if "soldier" not in presets._STYLES:
    # costume.glsl numbers these right after the bean cast, so the engine's later additions are left out
    presets._STYLES = presets._STYLES[: presets._STYLES.index("coat")] + STYLES
    presets._EXPRESSIONS = presets._EXPRESSIONS[: presets._EXPRESSIONS.index("smug")] + MOODS
    ch._STYLES = presets._STYLES
    ch._EXPRESSIONS = presets._EXPRESSIONS
C = presets.CharacterSpec

lighting.SUNS.update(
    room=((-0.45, 0.44, 0.78), 0.12, 0.0),
    warm=((-0.46, 0.42, 0.78), 0.22, 0.0),
    lamp=((-0.35, 0.46, 0.80), 0.20, 0.30),
    gold=((-0.80, 0.34, 0.49), 0.80, 0.0),
    moon=((-0.48, 0.52, 0.70), 0.0, 0.88),
    back=((0.50, 0.62, -0.60), 0.0, 0.0),
    front=((-0.52, 0.64, 0.56), 0.0, 0.0),
)

# ---------------------------------------------------------------- materials
MAT, WOOD, RUB, GLOW, LEAF, DECAL, NET, CAMO, METAL = 90, 91, 92, 93, 94, 95, 96, 97, 98
GRASS, FIELD, DIRT, PLANK, STONE, WATER = 100, 101, 102, 103, 104, 105


@lru_cache(None)
def rgb(value):
    r, g, b = ImageColor.getrgb(value)
    return float(r * 65536 + g * 256 + b)


@lru_cache(None)
def _super(e, n, m):
    a = np.linspace(-pi / 2, pi / 2, m)[:, None]
    b = np.linspace(0, 2 * pi, n)[None]

    def pw(x, k):
        x = np.where(abs(x) < 1e-9, 0, x)
        return np.sign(x) * abs(x) ** k

    def grid(k):
        return np.stack(
            (pw(np.cos(a), k) * pw(np.sin(b), k), np.broadcast_to(pw(np.sin(a), k), (m, n)),
             pw(np.cos(a), k) * pw(np.cos(b), k)), 2)

    return grid(e), grid(2 - e)


def puff(m, p, size, col, k=MAT, R=eye3, e=0.35, ink=0.035, n=25, r=13):
    """Rounded box / pillow with an ink shell. size = full dimensions."""
    q, g = _super(e, n, r)
    s = np.asarray(size, float) / 2
    N = unit(g / s) @ R.T
    P = (q * s) @ R.T + p
    m.add(P, k, rgb(col), n=N, uv=q * s)
    if ink:
        m.add(P + ink * N, 3, n=N)


def ball(m, p, size, col, k=MAT, R=eye3, ink=0.035, n=19, r=11):
    puff(m, p, 2 * np.broadcast_to(size, 3), col, k, R, 1.0, ink, n, r)


def turned(m, p, rad, h, col, k=MAT, R=eye3, ink=0.035, n=29, depth=1.0):
    q = lathe(rad, h, n)
    q[:, :, 2] *= depth
    N = normals(q)
    m.add(q @ R.T + p, k, rgb(col), n=N @ R.T, uv=q)
    if ink:
        m.add((q + ink * N) @ R.T + p, 3, n=N @ R.T)


def rod(m, a, b, r, col, k=MAT, ink=0.03, n=11, r2=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    if L < 1e-5:
        return
    r2 = r if r2 is None else r2
    R = align(b - a)
    m.add(lathe([1e-3, r, r2, 1e-3], [0, 0, L, L], n) @ R.T + a, k, rgb(col))
    if ink:
        m.add(lathe([1e-3, r + ink, r2 + ink, 1e-3], [-ink, -ink, L + ink, L + ink], n) @ R.T + a, 3)


def tube(m, pts, r, col, k=MAT, ink=0.022, n=9):
    path = np.asarray(pts, float)
    axis = unit(np.gradient(path, axis=0))
    ref = V(0, 0, 1) if np.max(abs(axis @ up)) > 0.9 else up
    x = unit(np.cross(axis, ref))
    z = np.cross(x, axis)
    a = np.linspace(0, 2 * pi, n)[None, :, None]
    N = x[:, None] * np.sin(a) + z[:, None] * np.cos(a)
    r = np.broadcast_to(np.asarray(r, float).reshape(-1, 1, 1), (len(path), 1, 1))
    m.add(path[:, None] + r * N, k, rgb(col), n=N)
    if ink:
        m.add(path[:, None] + (r + ink) * N, 3, n=N)


def ring(m, c, r, w, col, R=eye3, k=GLOW, n=49):
    """Flat torus around local Z: sound waves, tyres, rims."""
    a = np.linspace(0, 2 * pi, n)
    tube(m, c + np.stack((r * np.cos(a), r * np.sin(a), 0 * a), 1) @ R.T, w, col, k, 0, 7)


def quad(m, c, w, h, R, k, col, uv=None):
    x, y = np.array([-.5, .5]), np.array([-.5, .5])
    q = np.array([[[i * w, j * h, 0] for i in x] for j in y])
    U = np.array([[[i + .5, j + .5, 0] for i in x] for j in y])
    m.add(q @ R.T + c, k, col, n=np.broadcast_to(R[:, 2], q.shape), uv=U)


def decal(m, c, w, h, tile, R=eye3, frame=None, depth=.05):
    """Atlas picture facing local +Z. frame = colour of the backing board."""
    if frame:
        puff(m, c - R[:, 2] * depth * .5, (w + .09, h + .09, depth), frame, R=R, e=.12, ink=.03, n=17, r=9)
    quad(m, np.asarray(c) + R[:, 2] * .012, w, h, R, DECAL, float(tile))


def disc(m, c, r, tile, R=eye3, n=41):
    """Round atlas picture facing local +Z."""
    a = np.linspace(0, 2 * pi, n)
    edge = np.stack((np.sin(a), np.cos(a), 0 * a), 1)
    u = np.stack((edge * 1e-3, edge))
    m.add((u * r) @ R.T + c, DECAL, float(tile), n=np.broadcast_to(R[:, 2], u.shape), uv=u * .49 + V(.5, .5, 0))


def star(m, c, r, R=eye3, col="#f4f1e2", k=MAT):
    a = np.arange(11) * pi / 5
    rr = np.where(np.arange(11) % 2 == 0, r, .40 * r)
    edge = np.stack((rr * np.sin(a), rr * np.cos(a), 0 * a), 1)
    q = np.stack((edge * .001, edge))
    m.add(q @ R.T + c, k, rgb(col), n=np.broadcast_to(R[:, 2], q.shape), uv=q)


def blades(m, pos, h, col, rng, spread=.12, width=.035, lean=.35):
    """Vectorised grass. pos Nx3. Each blade is a bent 3x2 strip."""
    n = len(pos)
    ang = rng.uniform(0, 2 * pi, n)
    side = np.stack((np.cos(ang), 0 * ang, np.sin(ang)), 1)
    bend = np.stack((-np.sin(ang), 0 * ang, np.cos(ang)), 1) * rng.uniform(-1, 1, (n, 1)) * lean
    H = (h * rng.uniform(.6, 1.25, n))[:, None]
    base = pos + rng.uniform(-spread, spread, (n, 3)) * V(1, 0, 1)
    rows = []
    for f, w in ((0, 1), (.55, .8), (1, .06)):
        mid = base + up * H * f + bend * H * f * f
        rows += [mid - side * width * w, mid + side * width * w]
    q = np.stack(rows, 1)
    ar = np.zeros((n, 6, 11), "f4")
    ar[:, :, :3] = q
    ar[:, :, 3:6] = unit(up + .4 * bend[:, None] + 0 * q)
    ar[:, :, 6] = np.array([0, 0, .55, .55, 1, 1])
    ar[:, :, 9] = 99
    cols = np.array([rgb(c) for c in np.atleast_1d(col)])
    ar[:, :, 10] = cols[rng.integers(0, len(cols), n)][:, None]
    tri = np.array([0, 1, 2, 2, 1, 3, 2, 3, 4, 4, 3, 5], "i4")
    m.v.append(ar.reshape(-1, 11))
    m.i.append((tri[None] + 6 * np.arange(n, dtype="i4")[:, None]).ravel() + m.count)
    m.count += 6 * n


class Proto:
    """Build geometry once, place it many times."""

    def __init__(self, fn, *a, **k):
        m = Mesh()
        m.eye = V(0, 3, 60)
        register(m)
        fn(m, *a, **k)
        self.v, self.i = m.pack()

    def put(self, m, p, R=eye3, s=1.0, warp=None):
        v = self.v.copy()
        q = v[:, :3].astype(float)
        if warp is not None:
            q = warp(q)
        v[:, :3] = (q * s) @ R.T + p
        v[:, 3:6] = v[:, 3:6] @ R.T
        m.v.append(v)
        m.i.append(self.i + m.count)
        m.count += len(v)


# ---------------------------------------------------------------- cast
OLIVE = "#5f7a3c"
kaptan = C("Kaptan", "soldier", "#fffaf4", "#566f38", "#c9b27a", hair="#2b1f26", hat="#4c6634", expression="deadpan")
ressam = C("Ressam", "soldier", "#fffaf4", "#6b8443", "#d9c48c", hair="#a4522a", hat="#5d7a3e", expression="smile")
dekor = C("Dekorcu", "soldier", "#fffaf4", "#5d7747", "#c9b27a", hair="#caa14e", hat="#557040", expression="deadpan")
sesci = C("Sesci", "soldier", "#fffaf4", "#4f6b45", "#c9b27a", hair="#1f1a24", hat="#48663f", expression="deadpan")
koylu = C("Marcel", "peasant", "#fff6ea", "#3d6fb0", "#f2e6cc", hair="#d8d4d0", hat="#3a3f63", expression="deadpan")
kadin = C("Odette", "woman", "#fff6ea", "#c2413f", "#fff1d6", hair="#6d3a24", hat="#f0c04a", expression="surprised")
cocuk = C("Lucie", "woman", "#fff6ea", "#e8a52f", "#fff1d6", hair="#8a4a24", hat="#c2413f", expression="smile")
pilot = C("Pilot", "german", "#fff8f0", "#7a5236", "#e9dcc0", hair="#6d4429", hat="#7a5236", expression="deadpan")
general = C("General", "german", "#fff8f0", "#6a7480", "#b03034", hair="#bfc0c6", hat="#59636f", expression="deadpan")
subay = C("Subay", "german", "#fff8f0", "#5c6874", "#2c323c", hair="#3a2a26", hat="#4f5a66", expression="deadpan")
nobetci = C("Nobetci", "german", "#fff8f0", "#66737c", "#2c323c", hair="#8a6a3a", hat="#56626c", expression="deadpan")
asker = C("Asker", "soldier", "#fffaf4", "#60793f", "#c9b27a", hair="#5a3a28", hat="#536e3a", expression="deadpan")
CAST = (kaptan, ressam, dekor, sesci, koylu, kadin, cocuk, general, subay, nobetci, asker)


def register(m):
    """Keep palette slot order identical in cached and per-frame meshes (crowds)."""
    if not m.materials:
        m.materials += [(kaptan, "deadpan"), (asker, "deadpan"), (nobetci, "deadpan")]


def wide_helmet(m, head, H, col, chevron=0, strap=True, k=NET, tiltx=-.05):
    H = H @ tilt(tiltx)
    turned(m, head, [.70, .735, .715, .64, .50, .30, .12, .001],
           [.150, .185, .30, .455, .585, .672, .705, .712], col, k, H, .037, 41, 1.02)
    turned(m, head, [.001, .69, .70], [.165, .165, .152], "#2c2a2a", MAT, H, 0, 33, 1.02)
    if strap:
        for d in (-1, 1):
            a = np.linspace(0, 1, 9)
            pts = np.stack((d * (.535 - .30 * a ** 2.2), .17 - .66 * a ** .9, .16 + .22 * a), 1)
            tube(m, head + pts @ H.T, .013, "#8b5a2b", MAT, .008, 6)
    for j in range(chevron):
        for d in (-1, 1):
            a = head + H @ V(0, .47 - .062 * j, .655 + .035 * j)
            b = head + H @ V(d * .125, .405 - .062 * j, .665 + .035 * j)
            rod(m, a, b, .014, "#f6e6a8", MAT, .008, 6)


def cap_german(m, head, H, col, band):
    H = H @ tilt(-.10)
    turned(m, head, [.001, .50, .515, .51], [.17, .17, .20, .36], band, MAT, H, .035, 37)
    turned(m, head, [.50, .62, .70, .66, .40, .001], [.35, .43, .50, .56, .585, .59], col, MAT, H, .037, 37)
    q = V(0, .19, .43)
    puff(m, head + H @ q, (.78, .055, .46), "#1c1a22", RUB, H @ tilt(.34), .8, .025)
    ball(m, head + H @ V(0, .43, .60), (.05, .06, .03), "#f0c04a", METAL, H, .014, 11, 7)


def moustache(m, head, H, col, w=.17, y=-.155, h=.055, droop=.23):
    for d in (-1, 1):
        ball(m, head + H @ V(d * w * .62, y, .475 - .02), (w * .72, h, .05), col, MAT, H @ rot(d * .28) @ roll(-d * droop), .012, 15, 9)


def hair_back(m, head, H, col, low=-.12):
    q = lathe([.47, .53, .535, .50, .40, .001], [low - .16, low, .12, .30, .44, .55], 41)
    a = np.linspace(0, 2 * pi, 41)
    face = np.clip((np.cos(a) - .30) / .22, 0, 1)
    y = q[:, :, 1]
    q[:, :, 1] = np.maximum(y, face[None] * .235 + (1 - face[None]) * -9)
    N = normals(q)
    m.add(q @ H.T + head, MAT, rgb(col), n=N @ H.T, uv=q)
    m.add((q + .02 * N) @ H.T + head, 3, n=N @ H.T)


def beret(m, head, H, col="#b8322f"):
    B = H @ roll(-.16) @ tilt(-.1)
    turned(m, head + H @ V(.05, .02, 0), [.001, .50, .60, .62, .50, .25, .001], [.27, .27, .33, .42, .53, .585, .59], col, MAT, B, .035, 33)
    rod(m, head + B @ V(.05, .60, 0), head + B @ V(.07, .70, 0), .022, col, MAT, .015, 7)


def headphones(m, head, H, r=.60, y=.0, col="#2a2730"):
    a = np.linspace(-1.52, 1.52, 25)
    tube(m, head + np.stack((r * np.sin(a) * 1.0, y + .13 + (r - .02) * np.cos(a), 0 * a), 1) @ H.T, .033, col, METAL, .02, 8)
    for d in (-1, 1):
        ball(m, head + H @ V(d * .545, y - .02, .02), (.095, .17, .16), "#c9402f", RUB, H, .03, 17, 11)


def glasses(m, head, H, r=.108):
    for d in (-1, 1):
        ring(m, head + H @ V(d * .158, -.02, .505), r, .0125, "#241a26", H @ rot(d * .24), MAT, 25)
    rod(m, head + H @ V(-.05, 0, .525), head + H @ V(.05, 0, .525), .011, "#241a26", MAT, 0, 6)


def scarf(m, hip, B, col):
    turned(m, hip, [.20, .33, .35, .30, .2], [.98, .99, 1.07, 1.14, 1.15], col, MAT, B, .025, 25, .9)
    ball(m, hip + B @ V(.03, .93, .30), (.07, .11, .05), col, MAT, B, .02, 11, 7)


def dressing(m, t, hip, B, head, H, who, slot):
    spec = m.materials[slot][0]
    name = spec.name
    bare = getattr(m, "bare", ())
    helm = name not in bare
    if spec.style == "soldier":
        hair_back(m, head, H, spec.hair)
        if helm:
            wide_helmet(m, head, H, spec.hat, 3 if name == "Kaptan" else 0)
        if name == "Kaptan":
            moustache(m, head, H, "#2b1f26")
        if name == "Ressam":
            if not helm:
                beret(m, head, H)
            rod(m, head + H @ V(.50, -.04, .22), head + H @ V(.62, .36, -.10), .017, "#d59a4e", WOOD, .012, 7)
            ball(m, head + H @ V(.485, -.08, .25), (.035, .06, .035), "#3a86d8", MAT, H, .012, 9, 7)
        if name == "Sesci":
            headphones(m, head, H, .60 if not helm else .775, 0 if not helm else .0)
            glasses(m, head, H)
        if name == "Dekorcu":
            moustache(m, head, H, spec.hair, .125, -.17, .035, -.28)
    elif spec.style == "german":
        hair_back(m, head, H, spec.hair)
        if name == "Nobetci":
            turned(m, head, [.60, .655, .60, .57, .53, .40, .22, .001], [-.02, .02, .16, .30, .44, .575, .64, .66],
                   spec.hat, METAL, H @ tilt(-.06), .037, 37, 1.04)
        elif name == "Pilot":
            turned(m, head, [.50, .555, .57, .55, .46, .30, .001], [-.02, .02, .16, .30, .44, .54, .585], spec.hat, RUB, H @ tilt(-.22), .035, 33)
            for d in (-1, 1):
                ball(m, head + H @ V(d * .52, -.10, 0), (.10, .20, .17), spec.hat, RUB, H, .03, 13, 9)
                ring(m, head + H @ V(d * .17, .34, .50), .135, .035, "#e2b13c", H @ rot(d * .3) @ tilt(-.45), METAL, 25)
                ball(m, head + H @ V(d * .17, .34, .49), (.125, .125, .03), "#bfe6f2", RUB, H @ rot(d * .3) @ tilt(-.45), 0, 13, 9)
            scarf(m, hip, B, "#fff1d6")
        elif helm:
            cap_german(m, head, H, spec.hat, "#2b3038" if name == "Subay" else "#b03034")
        if name == "General":
            moustache(m, head, H, "#c9c9cf", .20, -.16, .06, .34)
            if not getattr(m, "monocle_off", False):
                ring(m, head + H @ V(.158, -.02, .508), .112, .014, "#d9a62b", H @ rot(.24), METAL, 27)
        for d in (-1, 1):
            puff(m, hip + B @ V(d * .30, 1.03, 0), (.20, .06, .24), "#d9b04a" if name == "General" else "#2c323c", MAT, B @ roll(-d * .5), .5, .02, 13, 9)
    elif spec.style == "peasant":
        hair_back(m, head, H, spec.hair)
        beret(m, head, H, spec.hat)
        moustache(m, head, H, "#d8d4d0", .19, -.16, .062, .30)
        scarf(m, hip, B, "#d23b36")
    elif spec.style == "woman":
        hair_back(m, head, H, spec.hair, -.26)
        turned(m, head, [.545, .57, .55, .43, .25, .001], [.12, .17, .32, .49, .575, .60], spec.hat, MAT, H @ tilt(-.32), .03, 33)
        turned(m, hip, [.66, .665, .52, .36], [-.60, -.55, -.15, .16], spec.body, MAT, B, .035, 29, .9)
        turned(m, hip, [.672, .678, .676], [-.60, -.52, -.46], "#fff1d6", MAT, B, 0, 29, .9)


ch._costume = dressing


def bust(m, t, spec, p, B, H, mood, hands, s=1.0):
    """Torso, head and arms only, for people sitting inside things. p = hip."""
    from engine.animation.motion import _scale
    who, slot = ch._material(m, spec, mood)
    p = np.asarray(p, float)
    first = len(m.v)
    head = p + B @ V(0, 1.49, .08)
    m.shape(p, .36 * V(.009, .54, .78, .953, 1.056, 1.01, .934, .87, .61, .001), [0, .003, .026, .067, .25, .53, .9, 1.02, 1.1, 1.136], 5, slot, B, 33, .84)
    ch._skull(m, head, H, who, spec, slot)
    dressing(m, t, p, B, head, H, who, slot)
    for d, h in zip((-1, 1), hands):
        h = p + (np.asarray(h) - p) / s
        a = p + B @ V(d * .33, .87, .03)
        m.leg(a, (a + h) / 2 + B @ V(.12 * d, -.12, -.1), h, d, .032)
        ch.mitten(m, h, a, d, B)
    _scale(m, first, p, s)
    return p + s * (head - p)

# ---------------------------------------------------------------- shaders
_code = rend._code


def swap(src, old, new, count=1):
    if src.count(old) < 1:
        raise ValueError(f"Shader text changed: {old[:60]}")
    return src.replace(old, new)


def code(path):
    src = _code(path)
    base = path.replace(".glsl", "")
    if base == "common":
        src = swap(src, "col=mix(col,vec3(.049,.098,.254)+.185*a,storm);", """
    vec3 night=mix(vec3(.105,.17,.66),vec3(.018,.035,.30),smoothstep(-.02,.75,h));
    night=mix(night,vec3(.16,.22,.72),smoothstep(.56,.72,a)*.45);
    vec2 g=d.xy*vec2(70.,70.)+d.zz*31.;
    vec2 id=floor(g);
    float st=hash(id);
    night+=vec3(.9,.95,1.)*step(.985,st)*(1.-smoothstep(.05,.13,length(fract(g)-.5)))*smoothstep(.05,.25,h);
    vec3 md=normalize(vec3(.42,.50,-.76));
    float mo=length(d-md);
    night=mix(night,vec3(.93,.95,1.02)-.10*smoothstep(.55,.7,noise(d.xy*3.)),1.-smoothstep(.098,.102,mo));
    night+=vec3(.20,.28,.62)*exp(-mo*5.);
    col=mix(col,night,smoothstep(.5,.9,storm));""")
        src = swap(src, "vec3(1.09,1.074,1.02),smoothstep(.607,.712,a))", "vec3(1.12,1.10,1.06),smoothstep(.61,.66,a))")
        src = swap(src, "smoothstep(.605,.632,a)*smoothstep(.045,.16,h)*.86", "smoothstep(.612,.622,a)*smoothstep(.03,.10,h)*.95")
        return src
    if base == "costume":
        return (HERE / "costume.glsl").read_text(encoding="utf-8")
    if base == "finish.frag":
        # slightly smaller bokeh keeps the graphic outlines crisp
        return swap(src, "min(.02,.0063*", "min(.0115,.0040*")
    if base != "model.frag":
        return src
    src = swap(src, "        if(v>=17.)return sohoFace(p,c);\n", "")
    src = src.replace("v>=17.", "v>=99.")  # the engine's own coat cast is not in this film
    src = swap(src, "int slot,mood;", "int slot,mood;\nfloat gsh=1.;")
    src = swap(src, "float mask=smoothstep(.27,.31,p.y+.043*p.x);\n    vec3 c=mix(palette[slot+1],vec3(.788,.786,.922),mask);",
               "vec3 c=palette[slot+1];")
    src = swap(src, "if(v>=13.)return beanFace(p,c,v);", "return heroFace(p,c);")
    src = swap(src, "c=mix(c,palette[slot+6],.46*", "c=mix(c,palette[slot+6],.20*")
    src = swap(src, "vec3 shadowTint=mix(vec3(.368,.364,.562),vec3(.432,.302,.459),dawn);",
               "vec3 shadowTint=mix(vec3(.60,.60,.80),vec3(.66,.50,.66),dawn);")
    src = swap(src, "vec3 keyTint=mix(vec3(1.09,1.016,.93),vec3(1.19,.996,.76),dawn);",
               "vec3 keyTint=mix(vec3(1.02,1.01,.985),vec3(1.10,.99,.84),dawn);")
    src = swap(src, "float key=smoothstep(-.49,.32,sweep+.05);", "float key=smoothstep(-.62,-.22,sweep+.05);")
    src = swap(src, "mix(vec3(1.),vec3(.698,.682,.831),band);", "mix(vec3(1.),vec3(.93,.92,.97),band);")
    src = swap(src, "col=v>=13.?beanClothes(v):clothes(v);", "col=v>=13.?beanClothes(v):clothes(v);") if False else src
    src = swap(src, "col*=mix(vec3(.48,.462,.677),vec3(1.16,1.057,.981),smoothstep(-.63,.43,sweep));",
               "col*=mix(vec3(.55,.54,.72),vec3(1.12,1.07,1.),smoothstep(-.50,-.12,sweep));")
    src = swap(src, "if(k==8)col=v==2.?vec3(.23,.105,.148):v<0.?vec3(.294,.249,.414):vec3(.153,.136,.273);",
               "if(k==8)col=vec3(.165,.10,.155);")
    src = swap(src, "if(k==10)col=vec3(.284,.098,.093);", "if(k==10)col=vec3(.21,.125,.13);")
    src = swap(src, "if(k==11)col=v>0.?vec3(1.,.663,.168):vec3(.328,.383,.498);", "if(k==11)col=vec3(.30,.33,.22);")
    src = swap(src, "if(k==20||k==40||k==41||k==44||k==24)", "gsh=sh;if(k==20||k==40||k==41||k==44||k==24||k>=80)")
    src = swap(src, "sh=min(sh,shadow(actor,localSun*vec4(P,1.),.00156,.00182));",
               "sh=min(sh,shadow(actor,localSun*vec4(P,1.),.00156,.00182));gsh=sh;")
    src = swap(src, "solar*vec4(P,1.),.00041,.00063)", "solar*vec4(P+N*.05,1.),.00041,.0010)")
    src = swap(src, "paint(col,k,P,n,nl,a,grit);", "if(k>=90)col=stage(k,P,n,nl,nv,a,grit,high);")
    src = swap(src, "void main(){\n    bool painted", (HERE / "stage.glsl").read_text(encoding="utf-8") + "\nvoid main(){\n    bool painted")
    src = swap(src, "k<20?vec3(.66,.745,.972):vec3(.249,.363,.647),storm)", "k<20?vec3(.70,.76,1.02):vec3(.62,.68,1.16),storm)")
    src = swap(src, "vec3(.157,.261,.489),storm);", "vec3(.095,.15,.60),storm);")
    src = swap(src, "k==20||k==40||k==31||k==44||k==68)&&n.y", "k==20||k==40||k==31||k==44||k==68||k>=100)&&n.y")
    # emissive materials ignore night tint, fog and wash
    src = swap(src, "    color=vec4(col,dist);", "    if(k==93)col=lampcol(seedValue)*1.32;\n    color=vec4(col,dist);")
    src = swap(src, "vec3(1.39,1.159,.758),vec3(1.73,1.051,.419),dawn),vec3(.574,1.23,1.84),storm)",
               "vec3(1.30,1.24,1.08),vec3(1.62,1.14,.56),dawn),vec3(.80,1.10,1.75),storm)")
    return src


rend._code = code


# ---------------------------------------------------------------- picture atlas + per-set worlds
_tex = rend._textures


def textures(ctx, signs):
    letters, field, _ = _tex(ctx, ())
    from atlas import atlas
    tex = rend._load_texture(ctx, atlas())
    tex.anisotropy = 8
    return letters, field, tex


rend._textures = textures
SETS = {}


def stage_set(name):
    def keep(fn):
        SETS[name] = fn
        return fn
    return keep


SHOTSET = {}
_select = rend.Renderer._select


def select(self, shot):
    if shot is self.current:
        return
    if not hasattr(self, "lands"):
        self.lands = {}
    key = SHOTSET.get(shot.name)
    if key not in self.lands:
        m = Mesh()
        register(m)
        SETS[key](m)
        v, i = m.pack()
        ctx = self.ctx
        buf, idx = ctx.buffer(v.astype("f4")), ctx.buffer(i.astype("i4"))
        self.lands[key] = (
            ctx.vertex_array(self.model, [(buf, "3f 3f 3f f f", "pos", "nrm", "uv3", "kind", "seed")], idx),
            ctx.vertex_array(self.depth, [(buf, "3f 24x f 4x", "pos", "kind")], idx))
        print("set", key, len(v), "verts", flush=True)
    self.land = self.lands[key]
    _select(self, shot)


rend.Renderer._select = select
_init = rend.Renderer.__init__


def init(self, *a, **k):
    """Ground, ink shells and glowing lines stay out of the shadow maps."""
    _init(self, *a, **k)
    self.depth = self.ctx.program(
        vertex_shader="#version 330\nuniform mat4 vp;in vec3 pos;in float kind;"
        "void main(){bool off=kind==3.||kind==40.||kind==93.||(kind>=100.&&kind<104.)||kind==105.;"
        "gl_Position=off?vec4(0.,0.,2.,1.):vp*vec4(pos,1.);}",
        fragment_shader="#version 330\nvoid main(){}")
    self.cast = self.ctx.vertex_array(self.depth, [(self.buf, "3f 24x f 4x", "pos", "kind")], self.idx)


rend.Renderer.__init__ = init
