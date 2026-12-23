"""El Arabası: cast, wheelbarrow, sand and small props. Everything is drawn in code."""
from dataclasses import replace
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

from engine.characters import _material
from engine.core import V, ease, eye3, lathe, lerp, normals, rot, roll, sat, tilt, unit, up
from engine.toon import TONES, B, act, bez, shader, shape, stride, tube, who
from engine.toon import look as _look

P = Path(__file__).parent
SHADER = "uniform float season,shine;\n" + shader((P / "surfaces.glsl").read_text(encoding="utf-8"))
SAND, ROAD, GRASS, LEAF, PLASTER, ENAMEL, BURLAP, HILL, EARTH, STAGE, STRIPE, TILE, TIMBER, PARQUET = 120, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 132, 133, 134
WHITE, NAVY = "#f7f2e8", "#2b4590"

dede = who("Dede", "coat", "#6f7f35", "#e0a63c", WHITE, "#8a5a34", "#c8402f", hair="short", w=.40, L=1.14)
sef = who("Sef", "coat", NAVY, "#dfe4ea", "#2c2028", "#2b4590", "#c8323c", hair="short", beard="handle", w=.42, L=1.42)
sef2 = replace(sef, spec=replace(sef.spec, name="Sef gri", hair="#9a96a0"))
sef3 = replace(sef, spec=replace(sef.spec, name="Sef beyaz", hair=WHITE))
genc = who("Genc", "coat", NAVY, "#dfe4ea", "#a4502a", "#2b4590", "#c8323c", hair="short", gear="glasses", w=.30, L=1.60)
topar = who("Topar", "coat", NAVY, "#dfe4ea", "#4a3226", "#2b4590", "#c8323c", hair="short", beard="stub", w=.55, L=1.10)
ayse = who("Ayse", "gown", "#c2456b", "#f6e7c8", "#5a2f22", "#f0b63a", "#3b8f8a", hat="scarf", hair="", w=.36, L=1.30)
hasan = who("Hasan", "apron", "#2f8f86", "#b9814a", "#35231f", "#d9b26a", "#e6c469", hat="flat", hair="short", beard="walrus", w=.44, L=1.30)
veli = who("Veli", "coat", "#d2752c", "#f2e2b8", "#3a2a30", "#4a3a5a", "#2f7f9a", hat="bowler", hair="short", w=.34, L=1.5)
CAST = tuple(w.spec for w in (dede, sef, sef2, sef3, genc, topar, ayse, hasan, veli))
OFFICERS = {"Sef", "Sef gri", "Sef beyaz", "Genc", "Topar"}


def look(m, season=0, shine=0., fabric=1., **k):
    _look(m, fabric=fabric, **k)
    m.uniforms.update(season=float(season), shine=float(shine))


# ------------------------------------------------------------------ people
def soft(m, p, r, y, k, slot, R=eye3, n=61, rows=5, z=1.):
    """Lathe through a smooth profile, so no facets show at full size."""
    r, y = np.asarray(r, float), np.asarray(y, float)
    s = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(y)) + 1e-6)]
    u = np.unique(np.concatenate([np.linspace(a, b, rows) for a, b in zip(s, s[1:])]))
    q = lathe(PchipInterpolator(s, r)(u), PchipInterpolator(s, y)(u), n)
    q[:, :, 2] *= z
    m.add(q @ R.T + np.asarray(p, float), k, slot, uv=q)


def kepi(m, h, H, slot, chief=False):
    T = H @ tilt(-.07)
    soft(m, h, [.01, .53, .545, .54, .585, .69, .70, .60, .30, .01], [.19, .19, .22, .36, .42, .585, .625, .665, .70, .705], 18, slot, T)
    soft(m, h, [.535, .562, .562, .535], [.215, .225, .345, .355], 80, TONES["gold" if chief else "steel"], T, rows=2)
    # peak
    a = np.linspace(-1.12, 1.12, 25)
    rows = []
    for r, y in ((.50, .225), (.60, .205), (.74, .150), (.80, .105), (.79, .088), (.60, .175), (.50, .200)):
        rows.append(np.stack((r * np.sin(a) * .93, y - .045 * np.cos(a) * (r > .55) + .02 * np.abs(a), .50 * np.cos(a) + (r - .50) * np.cos(a) * 1.05), 1))
    q = np.stack(rows)
    m.add(q @ T.T + h, 80, TONES["black"], uv=q, closed=False)
    c = h + T @ V(0, .47, .585)
    m.ball(c, V(.085, .10, .03), 80, TONES["gold"], T @ tilt(-.35), 17, 9)
    m.ball(c + T @ V(0, 0, .022), V(.045, .055, .02), 80, TONES["red"], T @ tilt(-.35), 13, 9)


def kasket(m, h, H, slot):
    T = H @ tilt(.06)
    soft(m, h + T @ V(0, 0, -.02), [.01, .53, .57, .60, .56, .40, .20, .01], [.20, .20, .24, .33, .44, .525, .555, .56], 18, slot, T, z=1.04)
    m.ball(h + T @ V(0, .225, .47), (.40, .038, .235), 18, slot, T @ tilt(.16), 31, 13)
    m.ball(h + T @ V(0, .565, -.02), .045, 18, slot, T, 13, 9)


def sakal(m, h, H, slot):
    """White chin beard that leaves the smile free."""
    for i, (x, y, z, r) in enumerate(((0, -.545, .27, .165), (-.17, -.50, .27, .15), (.17, -.50, .27, .15), (-.32, -.40, .20, .14), (.32, -.40, .20, .14),
                                      (-.43, -.26, .10, .12), (.43, -.26, .10, .12), (0, -.66, .22, .12), (-.12, -.63, .20, .11), (.12, -.63, .20, .11))):
        m.ball(h + H @ V(x, y, z), (r, r * 1.05, r * .85), 6, slot, H @ roll(.3 * x), 19, 13)
    for d in (-1, 1):                                   # bushy brows
        m.ball(h + H @ V(d * .165, .135, .455), (.105, .036, .035), 6, slot, H @ roll(-d * .14) @ rot(d * .3), 15, 9)


def finish(m, w, mood, gaze, head, H, hat=True):
    spec = w.spec if gaze is None else replace(w.spec, gaze=tuple(gaze))
    _, slot = _material(m, spec, mood)
    if w.spec.name in OFFICERS:
        if hat:
            kepi(m, head, H, slot, w.spec.name.startswith("Sef"))
        for d in (-1, 1):                               # shoulder boards
            m.box(m.chest + V(0, .30, 0) * 0 + m.shoulder[d], (.20, .05, .17), 80, TONES["gold"], m.body)
    if w.spec.name == "Dede":
        sakal(m, head, H, slot)
        if hat:
            kasket(m, head, H, slot)


def _shoulders(m, w, p, yaw, k):
    s = k.get("scale", 1.) * w.size
    A = rot(yaw)
    Bd = A @ rot(k.get("twist", 0)) @ roll(k.get("bank", 0)) @ tilt(k.get("lean", 0))
    L = w.L - (.55 if k.get("sit") else 0)
    hip = np.asarray(p, float) + A @ V(0, (L + k.get("bob", 0)) * s, 0)
    m.body = Bd
    m.shoulder = {d: hip + s * (Bd @ V(d * w.w * .80, 1.045, .0)) for d in (-1, 1)}
    m.chest = V(0, 0, 0)


def person(m, t, w, p, yaw=0., mood=None, hands=None, hat=True, **k):
    r = act(m, t, w, p, yaw, mood, hands, **k)
    _shoulders(m, w, p, yaw, k)
    finish(m, w, mood, k.get("gaze"), r[1], r[2], hat)
    return r


def walker(m, t, w, origin, yaw=0., t0=0., step=.66, cadence=1.9, mood=None, hands=None, hat=True, **k):
    k.setdefault("lean", .05)
    ph = (t - t0) * cadence
    k.setdefault("bob", .055 * sin(ph * pi) ** 2)
    k.setdefault("bank", .03 * cos(ph * pi))
    r = stride(m, t, w, origin, yaw, step, cadence, hands=hands, phase=-t0 * cadence, mood=mood, **k)
    _shoulders(m, w, r[3], yaw, k)
    finish(m, w, mood, k.get("gaze"), r[1], r[2], hat)
    return r


# ------------------------------------------------------------------ wheelbarrow
def loop(a, b, n=49, e=3.6):
    t = np.linspace(0, 2 * pi, n)
    s, c = np.sin(t), np.cos(t)
    return np.stack((a * np.sign(s) * np.abs(s) ** (2 / e), b * np.sign(c) * np.abs(c) ** (2 / e)), 1)


def tray(y0, y1, inset=0., steps=7):
    """Rings of the pan from floor to rim: x, y, z in barrow space."""
    out = []
    for u in np.linspace(0, 1, steps):
        a, b, zc = lerp(.33, .60, u) - inset, lerp(.42, .86, u) - inset, lerp(-.86, -.92, u)
        q = loop(a, b)
        out.append(np.stack((q[:, 0], np.full(len(q), lerp(y0, y1, u)), zc + q[:, 1]), 1))
    return out


def grain(x, z, s=0.):
    return .5 * np.sin(x * 9.1 + 2.1 * np.sin(z * 7 + s)) + .5 * np.sin(z * 10.7 + 1.7 * np.sin(x * 8 + s))


def barrow(m, p, yaw=0., tone="red", sand=1., lift=0., pitch=0., lean=0., spin=0., s=1., heap=.46, sand_k=SAND, body=True):
    """p is where the wheel meets the ground, +Z is forward. lift 0 stands on its legs, 1 is carried. Returns (point, grips)."""
    c = TONES[tone] if isinstance(tone, str) else tone
    p = np.asarray(p, float)
    R = rot(yaw) @ roll(lean) @ tilt(.125 * lift + pitch)
    ax = V(0, .43, 0)
    q = lambda x, y, z: p + s * (rot(yaw) @ ax + R @ (V(x, y, z) - ax))
    def put(pts, k, cc, closed=True, uv=None):
        pts = np.asarray(pts, float)
        w = p + s * (rot(yaw) @ ax + (pts - ax) @ R.T)
        m.add(w, k, cc, uv=pts if uv is None else uv, closed=closed)
    if body:
        outer, inner = tray(.60, 1.20), tray(.65, 1.20, .035)[::-1]
        floor = [np.broadcast_to(outer[0].mean(0), outer[0].shape)]
        put(np.stack(floor + outer), ENAMEL, c)
        put(np.stack(inner + [np.broadcast_to(inner[-1].mean(0), outer[0].shape)]), ENAMEL, c)
        rim = outer[-1]
        tube(m, p + s * (rot(yaw) @ ax + (rim - ax) @ R.T), .032 * s, 80, TONES["steel"], n=9)
        # wheel: tyre, rim, spokes
        W = R @ tilt(spin)
        a = np.linspace(0, 2 * pi, 41)
        hub = q(0, .43, 0)
        for r, w, k, cc in ((.36, .072, 80, TONES["black"]), (.285, .030, 80, TONES["steel"])):
            b = np.linspace(0, 2 * pi, 13)
            ring = np.stack([np.stack((w * np.sin(b), (r + w * np.cos(b)) * cos(x), (r + w * np.cos(b)) * sin(x)), 1) for x in a])
            m.add(hub + s * (ring @ W.T), k, cc, uv=ring)
        for j in range(6):
            x = j * pi / 3
            tube(m, [hub, hub + s * (W @ V(0, .29 * cos(x), .29 * sin(x)))], .020 * s, 80, TONES["steel"], n=7)
        for j in range(14):                             # tread
            x = j * 2 * pi / 14
            m.box(hub + s * (W @ V(0, .425 * cos(x), .425 * sin(x))), s * V(.11, .035, .06), 80, TONES["iron"], W @ tilt(x))
        m.ball(hub, s * V(.10, .065, .065), 80, TONES["steel"], R, 15, 9)
        # frame and handles
        for d in (-1, 1):
            tube(m, [q(d * .13, .43, .0), q(d * .20, .53, -.30), q(d * .30, .57, -.9), q(d * .38, .72, -1.5), q(d * .42, .93, -2.0), q(d * .42, .97, -2.12)], .042 * s, TIMBER, 0, n=10)
            tube(m, [q(d * .42, .965, -2.10), q(d * .42, 1.0, -2.42)], .052 * s, 80, TONES["black"], n=11)
            tube(m, [q(d * .36, .60, -1.32), q(d * .44, .02, -1.46)], .036 * s, 80, TONES["steel"], n=9)
            m.box(q(d * .44, .02, -1.46), s * V(.13, .035, .16), 80, TONES["steel"], R)
            for z in (-.45, -1.25):
                m.ball(q(d * lerp(.30, .36, -z), .74, z), .028 * s, 80, TONES["steel"], n=9, m=7)
        tube(m, [q(-.44, .30, -1.40), q(.44, .30, -1.40)], .024 * s, 80, TONES["steel"], n=8)
        tube(m, [q(-.14, .43, 0), q(.14, .43, 0)], .035 * s, 80, TONES["iron"], n=9)
    if sand > .01:
        y0 = lerp(.70, 1.13, sat(sand * 1.6))
        u0 = (y0 - .60) / .60
        a, b, zc = lerp(.33, .60, u0) - .04, lerp(.42, .86, u0) - .04, lerp(-.86, -.92, u0)
        rows = []
        for r in np.linspace(1, 0, 15):
            l = loop(a * r, b * r, 49, lerp(2.2, 3.6, r))
            h = heap * sand * (1 - r ** 1.7) ** .9
            rows.append(np.stack((l[:, 0], y0 + h + .030 * grain(l[:, 0], l[:, 1]) * (1 - r ** 6), zc + l[:, 1]), 1))
        put(np.stack(rows), sand_k, 1)
    return q, [q(-.42, .985, -2.27), q(.42, .985, -2.27)]


REACH = 2.72                                             # from the old man's feet to the wheel


def pusher(m, t, w=dede, x0=0., t0=0., z=0., yaw=pi / 2, tone="red", sand=1., step=.60, cadence=1.9, mood="smile", origin=None, extra=None, heap=.46, **k):
    """Old man and barrow as one moving thing. x0 is where he stands at t0. Returns (his ground point, barrow point function)."""
    ph = (t - t0) * cadence
    A = rot(yaw)
    o = (V(x0, 0, z) if origin is None else np.asarray(origin, float))
    p = o + A[:, 2] * ph * step
    wob = .018 * sin(ph * pi * 2 + .6)
    wheel = p + A[:, 2] * REACH
    q, grips = barrow(m, wheel, yaw, tone, sand, 1., .012 * sin(ph * pi * 2), wob, ph * step / .43, heap=heap)
    k.setdefault("lean", .13)
    hands = [A.T @ (g - p) for g in grips]
    r = walker(m, t, w, o, yaw, t0, step, cadence, mood, hands, **k)
    if extra:
        extra(m, t, q)
    return p, q, r


# ------------------------------------------------------------------ sand
def pour(m, a, t, h, n=130, r=.10, spread=.5, rate=1.5, v=V(0, 0, 0), size=.018, seed=3, a0=1.):
    """Endless stream of grains from a, falling h."""
    g = np.random.default_rng(seed).random((5, n))
    u = (g[0] + t * rate) % 1
    an = g[1] * 2 * pi
    rr = r * np.sqrt(g[2]) * (1 + spread * u)
    q = np.asarray(a, float) + np.stack((rr * np.cos(an), -h * u ** 1.7, rr * np.sin(an)), 1) + np.asarray(v) * u[:, None]
    m.air.emit(q, size * (.6 + .9 * g[3]), a0, 8, g[4])


def blast(m, c, age, n=420, speed=5., size=.030, g=9., seed=5, floor=None):
    """One burst of sand thrown from c."""
    if age < 0 or age > 2.2:
        return
    r = np.random.default_rng(seed)
    d = r.normal(size=(n, 3)); d[:, 1] = np.abs(d[:, 1]) * 1.3 + .3
    d = unit(d) * (speed * (.25 + .85 * r.random(n)))[:, None]
    q = np.asarray(c, float) + d * age * V(1, 1, 1) - V(0, .5 * g * age * age, 0)
    if floor is not None:
        q[:, 1] = np.maximum(q[:, 1], floor + .01)
    m.air.emit(q, size * (.5 + 1.2 * r.random(n)), 1., 8, r.random(n))
    f = r.normal(size=(46, 3)) * .5
    m.air.emit(np.asarray(c) + f * (0.3 + 2.6 * age ** .6) + V(0, .5 * age, 0), .25 + 1.0 * age ** .6, .26 * max(0, 1 - age / 1.3), 9, r.random(46))


def dune(m, c, r, h, k=SAND, seed=0., n=65, rows=26):
    """Heap with a soft crest and slipped flanks."""
    a = np.linspace(0, 2 * pi, n)
    out = []
    for u in np.linspace(1, 0, rows):
        wob = 1 + .10 * np.sin(3 * a + seed) + .05 * np.sin(7 * a + 2 * seed)
        x, z = r * u * wob * np.sin(a), r * u * wob * np.cos(a)
        y = h * (1 - u) ** 1.05 * (1 + .07 * np.sin(5 * a + u * 6 + seed) * u) - .10 * h * np.exp(-(u / .16) ** 2) + .02 * h * grain(x * 1.2 / r * 3, z / r * 3.6, seed) * u
        out.append(np.stack((x, y - .04 * (u == 1), z), 1))
    m.add(np.asarray(c, float) + np.stack(out), k, 0)


def mound(m, p, r, h, R=eye3, seed=1., k=SAND):
    """Small heap that belongs to a prop or a hat."""
    a = np.linspace(0, 2 * pi, 33)
    q = np.stack([np.stack((r * u * np.sin(a), h * (1 - u ** 1.6) + .06 * h * np.sin(5 * a + seed) * u, r * u * np.cos(a)), 1) for u in np.linspace(1, 0, 9)])
    m.add(q @ R.T + np.asarray(p, float), k, 1, uv=q)


# ------------------------------------------------------------------ props
def sieve(m, c, R=eye3, r=.62, fill=0.):
    c = np.asarray(c, float)
    shape(m, c, r * np.array([.96, 1.03, 1.05, 1.05, 1.0, .96]), [-.10, -.11, -.08, .12, .14, .12], 93, .3, R, 41)
    for i in np.linspace(-.86, .86, 11):
        l = r * np.sqrt(1 - i * i) * .97
        for a, b in ((V(i * r, -.07, -l), V(i * r, -.07, l)), (V(-l, -.065, i * r), V(l, -.065, i * r))):
            tube(m, [c + R @ a, c + R @ b], .011, 80, TONES["steel"], n=5)
    if fill > .02:
        mound(m, c + R @ V(0, -.05, 0), r * .92 * min(1, .45 + fill), .34 * fill, R)


def detector(m, grip, head, t, on=0.):
    grip, head = np.asarray(grip, float), np.asarray(head, float)
    d = unit(head - grip)
    tube(m, [grip - d * .45, grip, head], .030, 80, TONES["steel"], n=9)
    tube(m, [grip - d * .12, grip + d * .16], .050, 80, TONES["black"], n=9)
    m.box(grip - d * .36 + V(0, .09, 0), (.18, .16, .26), 80, TONES["orange"])
    a = np.linspace(0, 2 * pi, 33)
    for r, w in ((.34, .038), (.18, .026)):
        tube(m, head + np.stack((r * np.cos(a), 0 * a, r * np.sin(a)), 1), w, 80, TONES["orange" if r > .2 else "black"], n=9)
    m.ball(grip - d * .36 + V(0, .22, 0), .055, 80, TONES["alarm"] if on > .5 else TONES["wine"], n=13, m=9)


def magnifier(m, c, R, s=1., eye=None, glow=False):
    """Lens centred on c, looking along R's +Z. eye=(x,y) puts a huge eye in the glass."""
    c = np.asarray(c, float)
    a = np.linspace(0, 2 * pi, 41)
    tube(m, c + s * (np.stack((.34 * np.cos(a), .34 * np.sin(a), 0 * a), 1) @ R.T), .040 * s, 80, TONES["gold"], n=11)
    tube(m, [c + s * (R @ V(.20, -.32, 0)), c + s * (R @ V(.46, -.78, 0))], .052 * s, 80, TONES["wood"], n=11)
    if eye is not None:
        m.ball(c - s * (R @ V(0, 0, .07)), s * V(.315, .315, .05), 80, TONES["white"], R, 33, 13)
        g = c + s * (R @ V(eye[0], eye[1], .0))
        m.ball(g - s * (R @ V(0, 0, .03)), s * V(.135, .15, .03), 80, TONES["black"], R, 21, 11)
        m.ball(g + s * (R @ V(-.045, .055, .0)), s * V(.040, .045, .012), 80, TONES["white"], R, 13, 9)
    return c + s * (R @ V(.40, -.66, 0))


def sack(m, p, R=eye3, s=1., full=1., open_=0.):
    r = np.array([.01, .30, .40, .44, .41, .30, .13, .10, .17, .19])
    y = np.array([0, .01, .10, .34, .62, .84, .95, 1.0, 1.09, 1.12])
    r = lerp(np.minimum(r, .16), r, full)
    y = y * lerp(.9, 1., full)
    soft(m, p, s * r, s * y, BURLAP, 0, R, 41, 4, lerp(.45, .85, full))
    if full > .5:
        shape(m, p, s * np.array([.10, .125, .10]), s * np.array([.95, .98, 1.01]), 80, TONES["wood"], R, 17)


def daisy(m, p, t, s=1., R=eye3):
    p = np.asarray(p, float)
    sw = .08 * sin(t * 6)
    top = p + s * (R @ V(sw, .52, 0))
    tube(m, bez(p, p + s * (R @ V(0, .3, 0)), top, 7), .018 * s, 80, TONES["teal"], n=7)
    F = R @ tilt(.9) @ roll(sw)
    for j in range(9):
        a = j * 2 * pi / 9
        m.ball(top + s * (F @ V(.115 * cos(a), 0, .115 * sin(a))), s * V(.075, .022, .042), 80, TONES["white"], F @ rot(-a), 11, 7)
    m.ball(top + s * (F @ V(0, .02, 0)), s * V(.062, .04, .062), 80, TONES["orange"], F, 13, 9)
    m.ball(p + s * (R @ V(.09, .2, 0)), s * V(.09, .02, .045), 80, TONES["olive"], R @ roll(.5), 11, 7)


def star(m, c, B_, r, tone="glow", spin=0., points=4):
    """Flat sparkle that faces the camera. B_ is the camera basis or any rotation."""
    c = np.asarray(c, float)
    a = np.linspace(0, 2 * pi, points * 2 + 1) + spin
    rr = np.where(np.arange(points * 2 + 1) % 2 == 0, r, r * .20)
    e = np.stack((rr * np.sin(a), rr * np.cos(a), 0 * a), 1) @ B_.T + c
    m.add(np.stack((e, np.broadcast_to(c, e.shape))), 80, TONES[tone], n=np.broadcast_to(B_[:, 2], (2, len(a), 3)), closed=False)


def twinkle(m, c, B_, r, spin=0.):
    """Sparkle that reads on pale skin: a glowing star on a dark one."""
    star(m, c, B_, r * 1.45, "orange", spin)
    star(m, np.asarray(c, float) + B_[:, 2] * .015, B_, r, "glow", spin)


def suitcase(m, p, R=eye3, open_=0.):
    p = np.asarray(p, float)
    q = lambda x, y, z: p + R @ V(x, y, z)
    B(m, q(0, .24, 0), (1.35, .46, .85), 80, TONES["wood"], R)
    for x in (-.45, .45):
        B(m, q(x, .24, 0), (.10, .48, .88), 80, TONES["bark"], R)
    L = R @ tilt(-open_)
    h = q(0, .48, -.42)
    B(m, h + L @ V(0, .07, .42), (1.35, .14, .85), 80, TONES["wood"], L)
    for x in (-.45, .45):
        B(m, h + L @ V(x, .07, .42), (.10, .16, .88), 80, TONES["bark"], L)
    B(m, q(0, .30, .44), (.16, .12, .05), 80, TONES["gold"], R)
    a = np.linspace(0, pi, 11)
    tube(m, [q(.22 * cos(x), .24 + .02, .44 + .16 * sin(x)) for x in a], .028, 80, TONES["bark"], n=8)


def spade(m, a, b):
    """Shovel from grip a to blade b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    tube(m, [a, b], .032, TIMBER, 0, n=9)
    X = unit(np.cross(d, V(0, 0, 1))); R = np.column_stack((X, -d, np.cross(X, -d)))
    m.ball(b + d * .20, V(.17, .26, .03), 80, TONES["steel"], R, 17, 11)
    tube(m, [a - X * .12, a + X * .12], .034, 80, TONES["red"], n=8)


def tree(m, p, h=5., seed=0):
    p = np.asarray(p, float)
    r = np.random.default_rng(seed)
    tube(m, [p, p + V(.05 * h * .3, h * .35, 0), p + V(0, h * .62, 0)], np.array([.055, .042, .025]) * h, TIMBER, 0, n=11)
    for j in range(9):
        a = j * 2.4 + r.random()
        q = p + h * V(.20 * cos(a) * (j > 0), .62 + .05 * j - .02 * (j % 3) * 2, .20 * sin(a) * (j > 0))
        m.ball(q, h * V(.19, .155, .19) * r.uniform(.8, 1.12), LEAF, r.random(), n=21, m=13)


def tuft(m, p, s, r):
    for _ in range(4):
        a, l = r.uniform(0, 2 * pi), s * r.uniform(.6, 1.15)
        d = V(cos(a), 0, sin(a))
        b = p + d * .07 * s
        w = V(-d[2], 0, d[0]) * .035 * s
        t = b + d * l * .35 + up * l
        q = np.array([[b - w, b + w], [lerp(b, t, .55) - w * .7 - d * .03 * l, lerp(b, t, .55) + w * .7 - d * .03 * l], [t, t]])
        m.add(q, GRASS, 0, n=np.broadcast_to(unit(V(.2, 1, .3)), q.shape), closed=False)
