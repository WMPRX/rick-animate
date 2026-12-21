"""Pompanin Kolu. Broad Street, 1854. Every shot starts on a spoken word."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parent if "__file__" in globals() else Path("stories/kolera")
sys.path[:0] = [str(P), str(P.parents[1])]
from math import cos, sin, pi
from dataclasses import replace
import numpy as np
from engine.scene import Scene
from engine.camera import Shot, project
from engine.core import V, up, eye3, rot, tilt, roll, align, unit, ease, lerp, sat, lathe
from art import atlas, uv
import kit
from kit import *
from sets import *

LENGTH = 94.6
SHOTS, DRAW, LOOK = [], {}, {}
D = lambda a, b, t: ease(a, b, t)
KP = (0, 0, 0)


def shot(name, start, cam, light="gun", at=None, ext=16, mist=(0, 0, 0, 0), grade=(1, 1, 1, 0), lamp=None, base=KP, sd=.16, rim=1., ink=2.2):
    """cam: rows of (time, eye, aim, fov[, bank]) relative to a stage origin."""
    base = np.asarray(base, float)
    keys = [(r[0], tuple(base + r[1]), tuple(base + r[2]), *r[3:]) for r in cam]
    centre = tuple(base + (at if at is not None else cam[len(cam) // 2][2]))

    def wrap(fn):
        SHOTS.append(Shot(name, start, keys, light=light, shadow=(np.array(centre), ext), sd=sd, rim=rim))
        DRAW[name] = fn
        LOOK[name] = dict(mist=mist, grade=grade, lamp=(0, 0, 0, 0) if lamp is None else (*(base + lamp[:3]), lamp[3]), inkLines=ink)
        return fn
    return wrap


GREEN = (.60, .68, .28)
under = who("Mort", "coat", "#2c2840", "#5b566e", "#4a3f52", "#1f1b2e", "#6b6880", hat="top", hair="short", beard="handle", w=.31, L=1.55)
snowh = snowb


def finger(m, i, d, c=3):
    """A pointing finger on the last actor's hand."""
    h = m.hands[i]; d = unit(np.asarray(d, float))
    tube(m, [h, h + d * .13, h + d * .24], [.042, .038, .030], 80, c, 8)


def sparks(m, p, age, n=26, size=1.):
    if 0 <= age < .7:
        r = np.random.default_rng(3).random((4, n))
        a = r[0] * 2 * pi; v = 1.2 + 3.2 * r[1]
        q = np.stack((np.cos(a) * v * age, (r[2] * 4.4 - 5.5 * age) * age, np.sin(a) * v * age), 1) * size
        m.air.emit(np.asarray(p) + q, .03 * size * (1.2 - age), .95 * (1 - age / .7), 6, r[3])


def ghost(m, p, s, t, mood="angry", yaw=0.):
    """The miasma drawn on the lecture board, loose in the street."""
    R = rot(yaw); p = np.asarray(p, float)
    first = len(m.v)
    blobs = [(-1.05, -.05, 0, .60), (-.45, .38, -.05, .70), (.38, .46, -.05, .74), (1.06, .02, 0, .60), (.45, -.32, .10, .64), (-.42, -.34, .10, .64), (0, .05, .22, .72)]
    for j, (x, y, z, r) in enumerate(blobs):
        w = 1 + .05 * sin(t * 3 + j * 1.9)
        c = p + s * (R @ V(x + .05 * sin(t * 2.2 + j), y + .06 * sin(t * 2.7 + j * 2), z))
        m.ball(c, s * r * w, 80, 24, R, 25, 17)
        for q in range(3):
            a = q * 2.1 + j * 1.3 + t * .5
            m.air.emit((c + s * r * 1.02 * (R @ V(cos(a) * .9, sin(a) * .8, .25)))[None], s * r * .55, .30, 4, .1 * j)
    f = lambda x, y, z=.98: p + s * (R @ V(x, y + .04 * sin(t * 2.7), z))
    for d in (-1, 1):
        m.ball(f(d * .27, .16, .90), s * V(.135, .17, .05), 80, 3, R, 17, 11)
        m.ball(f(d * .25, .13, .945), s * V(.065, .085, .03), 80, 16, R, 13, 9)
        if mood == "angry":
            tube(m, [f(d * .48, .46, .86), f(d * .10, .32, .96)], .045 * s, 80, 16, 8)
        else:
            tube(m, [f(d * .14, .42, .92), f(d * .46, .46, .84)], .045 * s, 80, 16, 8)
    a = np.linspace(-1, 1, 9)
    k = -1 if mood == "angry" else 1
    tube(m, np.array([f(.22 * x, -.17 + k * .10 * (x * x - .5), .955 - .06 * x * x) for x in a]), .036 * s, 80, 16, 8)
    m.air.emit(p + s * np.stack((np.linspace(-1.6, 1.6, 14), -.5 + .2 * np.sin(np.arange(14) * 2 + t), np.linspace(-.3, .5, 14)), 1), .55 * s, .26, 4, np.arange(14) / 14)


def crowd(m, t, rows):
    for w, x, z, y, mood, kw in rows:
        act(m, t, w, V(x, kw.pop("y", 0.), z), y, mood, **kw)


def laugh(t, ph, amp=1.):
    b = abs(sin(t * 9.5 + ph))
    return dict(bob=-.05 * b * amp, lean=.10 + .10 * b * amp, nod=-.16 + .14 * b, bank=.05 * sin(t * 5 + ph))


NOSE = (.035, 2.735, .68)
# ===================================================== I. THE HANDLE
CR = (.86, .42, .36)
@shot("acilis", 0, [(0, (17, 37, 40), (-2, 4, -22), 54, -5), (1.3, (5, 17, 25), (0, 4.5, -20), 58, 0), (2.4, (1.5, 15.2, 19), (0, 3.2, -14), 60, 1)], "kizil", (0, 0, -20), 62, (*CR, .27), sd=.22)
def _(m, t):
    pump(m, PUMP, PYAW)
    for i, (x, z) in enumerate(((-9.4, 6), (9.4, -8), (-9.4, -20), (20, -18), (-21, 0), (9.6, 8), (24, -40), (-24, -34))):
        smoke(m, V(x, 14.5, z), t + i, 2.1, 5, 22, 3.0, 1.5, .42, i)
    miasma(m, V(0, 1.2, -12), (9, 2, 34), t, 40, .22, r=1.6)


def cart(m, p, t, s=1.):
    p = np.asarray(p, float)
    B(m, p + V(0, .95, 0), (1.5, .12, 2.7), 93, .5)
    for d in (-1, 1):
        B(m, p + V(d * .76, 1.12, 0), (.08, .34, 2.7), 80, 6)
        tube(m, [p + V(d * .6, .95, -1.3), p + V(d * .42, 1.32, -2.75)], .05, 80, 5)
        c = p + V(d * .92, .62, -.1); a = np.linspace(0, 2 * pi, 27); r = .62
        w = c + np.stack((0 * a, r * np.sin(a), r * np.cos(a)), 1)
        tube(m, w, .055, 80, 0, 8)
        for j in range(8):
            q = j * pi / 4 + t * 2.4
            tube(m, [c, c + V(0, r * sin(q), r * cos(q))], .03, 80, 5, 6)
        m.ball(c, .10, 80, 2)
    for x, y, a in ((-.36, 1.24, .03), (.36, 1.24, -.05), (.02, 1.72, .10)):
        R = rot(a); c = p + V(x, y, 0)
        for z, w1 in ((-.55, .50), (.0, .62), (.55, .66)):
            pass
        q = np.array([(-.20, -1.12), (.20, -1.12), (.34, .52), (.22, 1.10), (-.22, 1.10), (-.34, .52)])
        ring = np.concatenate((q, q[:1]))
        rows = [np.c_[ring[:, 0] * f, np.full(7, h), ring[:, 1] * f] for f, h in ((.0, -.2), (1, -.2), (1, .17), (1.06, .17), (1.06, .23), (0, .23))]
        for j in range(5):
            quad = np.stack((rows[j], rows[j + 1]))
            for i in range(6):
                g = quad[:, i:i + 2]; n = unit(np.cross(g[0, 1] - g[0, 0] + 1e-9, g[1, 0] - g[0, 0] + g[1, 1] - g[0, 1] + 1e-9))
                mid = g.mean((0, 1)); n = n if n @ (mid + V(0, 1e-3, 0)) >= 0 else -n
                m.add(g @ R.T + c, 80, 6 if j < 2 else 5, n=np.broadcast_to(n @ R.T, (2, 2, 3)), uv=g, closed=False)
        B(m, c + V(0, .25, .25), (.08, .04, .7), 80, 2, R); B(m, c + V(0, .25, .40), (.30, .04, .08), 80, 2, R)


@shot("araba", 1.88, [(1.88, (-2.3, 2.9, 3.6), (.3, 1.75, -4), 52, 3), (4.0, (-2.9, 3.0, 2.9), (.3, 1.65, -3), 52, -2)], "kizil2", (0, 0, -3), 13, (.72, .44, .36, .30))
def _(m, t):
    u = t - 1.88
    o = V(.35, 0, -7.2)
    _, h, H, q = stride(m, t, under, o, 0., .58, 1.9, mood="sad", hands=[(-.42, 1.36, .45), (.42, 1.36, .45)], nod=.18, id="mort")
    cart(m, q + V(0, 0, 3.05), t)
    for w, x, z, y, md in ((widow, -3.1, -1.7, 1.0, "sad"), (flat, 3.5, -4.6, -.9, "sad"), (wash, 3.2, .1, -1.25, "sad")):
        act(m, t, w, V(x, .16 if abs(x) > 4.7 else 0, z), y, md, [(-.18, 1.7, .52), (.18, 1.62, .52)], nod=.22)
    miasma(m, V(0, .7, -4), (9, 1.0, 14), t, 34, .20, r=1.1)
    m.air.emit(V(0, 0, 0) + np.random.default_rng(4).random((60, 3)) * [9, 5, 14] + [-4.5, .1 , -11], .018, .7, 5, .3)


@shot("hasta", 3.98, [(3.98, (-1.0, 2.7, 2.7), (-5.2, 2.5, 1.65), 50, -3), (4.6, (-1.6, 2.6, 2.4), (-5.2, 2.55, 1.65), 48, -2), (5.36, (-1.9, 1.7, 2.3), (-5.2, 1.6, 1.65), 52, 7)], "kizil2", (-5, 0, 1.6), 11, (.55, .60, .34, .30), (.86, 1.02, .84, .45))
def _(m, t):
    f = ease(4.42, 5.0, t)
    act(m, t, sick, V(-5.1, .16, 1.75), pi / 2 - .1, "sick" if t < 4.45 else "shock", [(-.25, 1.35 + .2 * f, .42), (lerp(.24, .55, f), lerp(1.45, 2.7, f), .45)],
        nod=.2 - .55 * f, turn=.12 * sin(t * 7), bank=-.10 + .10 * sin(t * 4) + .5 * f, bob=-.95 * f * f, lean=-.25 * f)
    c = ease(4.5, 4.9, t)
    act(m, t, flat, V(-4.5, .16, 4.0 - .5 * c), pi / 2 + 1.05, "surprised", [(-.45, 1.7 + .6 * c, .75), (.45, 1.7 + .5 * c, .75)], lean=.2)
    miasma(m, V(-4.4, .7, 1.6), (5, 1.2, 4), t, 20, .30)


def bag(m, p, R=eye3, open_=0.):
    q = lambda x, y, z: np.asarray(p, float) + R @ V(x, y, z)
    B(m, q(0, .30, 0), (1.05, .58, .62), 80, 6, R)
    B(m, q(0, .06, 0), (1.09, .10, .66), 80, 16, R)
    for d in (-1, 1):
        B(m, q(0, .62 + .05 * open_, d * (.10 + .24 * open_)), (1.02, .16, .10), 80, 2, R @ tilt(d * .8 * open_))
        a = np.linspace(0, pi, 11)
        tube(m, np.array([q(.24 * cos(x), .66 + .24 * sin(x), d * (.12 + .26 * open_)) for x in a]), .03, 80, 16, 7)
    B(m, q(0, .46, .33), (.20, .16, .06), 80, 2, R); B(m, q(0, .43, .365), (.04, .07, .02), 80, 16, R)
    for d in (-1, 1):
        B(m, q(d * .36, .30, .32), (.10, .60, .03), 80, 26, R)


@shot("canta", 5.34, [(5.3, (1.9, .95, 2.3), (.62, .66, .1), 50, 4), (5.95, (1.5, 1.1, 2.4), (.55, .9, .1), 50, 2), (6.5, (.95, 1.9, 3.0), (.35, 2.4, 0), 52, 0)], "kizil2", (0, 0, 0), 9, (*CR, .20))
def _(m, t):
    u = ease(5.95, 6.5, t); r = ease(5.45, 5.85, t)
    bag(m, V(.75, .0, .35), rot(-.15), 1.)
    act(m, t, snow, V(0, 0, -.35), .10, "determined", [(-.55, 1.0, .5), (.66, lerp(1.35, .62, r) + 2.0 * u, lerp(.55, .74, r))], bob=-.62 * (1 - u), lean=.55 * (1 - u) + .02, nod=.45 * (1 - u))
    g = m.hands[1]
    if t > 5.86:
        wrench(m, g, rot(.1) @ roll(-.25 + .15 * u) @ tilt(.2), .95)


@shot("anahtar", 6.5, [(6.46, (.55, 1.05, 3.5), (.34, 2.75, 0), 52, -4), (7.52, (.42, 1.35, 3.0), (.34, 2.95, 0), 52, 0)], "kizil", (0, 0, 0), 9, (*CR, .30))
def _(m, t):
    u = ease(6.5, 6.86, t); h = 1 + .16 * sin(pi * sat((t - 6.86) / .25))
    act(m, t, snow, V(0, 0, 0), .05, "determined", [(-.46, 1.32, .14), (.66, 1.7 + .72 * u * h, .52)], turn=.14 * (1 - u), nod=.04, lean=-.03)
    wrench(m, m.hands[1], roll(-.10 - .2 * (1 - u)) @ tilt(.10), 1.05)
    sparks(m, m.hands[1] + V(.1, 1.2, .1), t - 6.92, 12, .5)


@shot("yuru", 7.5, [(7.46, (-1.4, 2.3, 9.5), (1.1, 1.7, -2), 54, 0), (9.1, (-.7, 2.5, 5.9), (1.9, 1.75, -2.4), 50, 0)], "kizil2", (0, 0, 0), 14, (*CR, .22))
def _(m, t):
    _, h, H, q = stride(m, t - 7.5, snow, V(-1.9, 0, 5.2), pi - .52, .80, 2.55, mood="determined", hands=[None, (.55, 1.55, .35)], id="yuru", phase=.4)
    wrench(m, m.hands[1], rot(pi - .5) @ roll(-.4) @ tilt(.5), .95)
    pump(m, PUMP, PYAW)
    bucket(m, PUMP + V(-.45, .08, .75))
    for w, x, z, y, md in ((b2, .9, -3.7, .9, "surprised"), (baker, 3.9, -4.4, -.5, "surprised"), (kid, 1.5, -.9, 2.8, "surprised")):
        act(m, t, w, V(x, 0, z), y, md, turn=.1 * sin(t * 2))


def lying_lever(m, hand, a, b=0.):
    """The freed lever, carried by its grip end."""
    R = rot(b) @ roll(a)
    lever(m, np.asarray(hand, float) - R @ V(.98, -.98, 0), R)


@shot("sok", 9.08, [(9.04, (3.1, 2.25, 1.9), (3.1, 1.75, -2.3), 46, -3), (9.72, (3.05, 2.2, 1.0), (3.0, 1.95, -2.3), 44, -2), (10.25, (3.4, 2.1, 5.0), (3.45, 2.0, -2.2), 56, 5), (11.05, (3.3, 2.1, 5.3), (3.4, 2.0, -2.2), 56, 3)], "kizil2", (2.5, 0, -2), 9, (*CR, .16), sd=.09)
def _(m, t):
    o = 9.80
    A = rot(PYAW)
    piv = PUMP + A @ (PIVOT + V(.10, 0, 0))
    tw = sat((t - 9.08) / .72)
    ratchet = .85 * (tw + .10 * sin(tw * 22))
    shake = .02 * sin(t * 70) * (t < o)
    if t < o:
        pump(m, PUMP + V(shake, 0, 0), PYAW, -.05 * sin(t * 24) * tw)
        R = A @ rot(pi / 2) @ roll(.2) @ tilt(0)
        W = PUMP + A @ V(2.05, 0, .55)
        ang = 2.25 - ratchet
        dv = A @ V(cos(ang) * .1, 0, 0)
        grip = piv + A @ V(.42 + .35 * sin(ratchet), -1.0 + .38 * ratchet, .42)
        act(m, t, b2, W, PYAW - 1.15, "yuck", None, lean=.18 + .1 * sin(t * 17), nod=.1, bob=-.12)
        first = len(m.v)
        wrench(m, grip, align(piv + V(0, 0, .08) - grip), .92)
        loc = rot(-(PYAW - 1.15)) @ (grip - W)
        del m.v[first:]; del m.i[first:]; m.count = sum(len(x) for x in m.v)
        # Redraw the worker with both hands on the wrench shaft.
        reset(m)
        pump(m, PUMP + V(shake, 0, 0), PYAW, -.05 * sin(t * 24) * tw)
        ax = align(piv + V(0, 0, .08) - grip)[:, 1]
        back = lambda q: tuple(rot(-(PYAW - 1.15)) @ (q - W))
        act(m, t, b2, W, PYAW - 1.15, "yuck", [back(grip - ax * .12), back(grip + ax * .22)], lean=.18 + .1 * sin(t * 17), nod=.1, bob=-.12)
        wrench(m, grip, align(piv + V(0, 0, .08) - grip), .92)
    else:
        a = t - o
        pump(m, PUMP, PYAW, None)
        W = PUMP + A @ V(2.05 + .5 * ease(0, .5, a), 0, .55)
        f = ease(0, .35, a)
        fn, h, H = act(m, t, b2, W, PYAW - .75, "shock" if a < .55 else "smile", [(-.62, 1.5 + 1.2 * f, .55), (.45, 1.5 + 1.0 * f, .60)], lean=-.42 * f * (1 - .6 * ease(.35, .8, a)), bob=-.12 * f, nod=-.1)
        lying_lever(m, m.hands[0], -.35 - .35 * f + .25 * sin(a * 14) * np.exp(-a * 3), 0)
        sparks(m, piv, a, 34)
        m.air.powder(piv, a / .8, .5)
    act(m, t, snow, PUMP + V(-1.35, 0, .15), .75, "determined" if t < 10.2 else "smug", [None, (.55, 2.0, .9)] if t < 9.9 else [(-.35, 1.5, .5), (.35, 1.55, .5)], turn=.1)
    if t < 9.9:
        finger(m, 1, V(1, -.1, -.35))


def reset(m):
    """Drop dynamic geometry already queued in this frame."""
    m.v.clear(); m.i.clear(); m.count = 0; m.soles.clear(); m.contacts.clear()


# ===================================================== II. MOCKERY AND THE OLD THEORY
@shot("halk", 10.98, [(10.94, (-2.4, 2.35, 6.6), (-2.3, 2.45, 0), 47, -2), (12.0, (-1.7, 2.4, 6.2), (-1.8, 2.5, 0), 47, 0), (12.5, (2.0, 2.5, 6.2), (2.2, 2.6, 0), 47, 1), (13.3, (2.5, 2.4, 5.6), (2.4, 2.6, 0), 47, 2)], "kizil2", (0, 0, 0), 11, (*CR, .2), sd=.12)
def _(m, t):
    g = ease(12.0, 12.5, t)
    for i, (w, x) in enumerate(((baker, -3.55), (flat, -2.25), (wash, -.98))):
        k = ease(11.3 + i * .22, 11.6 + i * .22, t)
        kw = laugh(t, i * 2., k)
        hands = [None, (.10, 2.62, .72)] if i == 0 else [(-.2, 1.55, .5), None] if i == 1 else [(-.38, 1.35, .32), (.38, 1.35, .32)]
        act(m, t, w, V(x, 0, .1 * (i == 1)), .12 * (1 - i), "smug" if k < .5 else "squint", hands, **kw)
    for i, (w, x) in enumerate(((gent, 1.05), (fat, 2.45), (thin, 3.75))):
        k = ease(12.55 + i * .15, 12.9 + i * .15, t)
        act(m, t, w, V(x, 0, .1 * (i == 1)), -.12 * i + .1, "smug", [(-.42, 1.35, .3), (.30, 2.35, .72)] if i == 0 else [(-.2, 1.7, .55), (.2, 1.62, .55)], turn=(.45 if i == 0 else -.4 if i == 2 else 0) * (1 - k), nod=-.08)


@shot("gulme", 13.24, [(13.2, (2.0, 2.35, 3.6), (2.55, 2.62, 0), 44, 8), (14.1, (2.2, 2.3, 2.7), (2.5, 2.72, 0), 46, -6)], "kizil2", (2, 0, 0), 9, (*CR, .25))
def _(m, t):
    act(m, t, fat, V(2.7, 0, 0), -.15, "squint", [(-.45, 1.35, .52), (.45, 1.35 + .1 * sin(t * 19), .55)], **laugh(t, 0, 1.6))
    act(m, t, gent, V(1.35, 0, -.55), .25, "squint", [None, (.62, 2.28, 1.0)], **laugh(t, 1.4, 1.1))
    finger(m, 1, V(.1, .1, 1))
    act(m, t, thin, V(3.95, 0, -.8), -.35, "squint", [(-.25, 1.9, .5), (.2, 1.9, .5)], **laugh(t, 2.4, 1.3))


@shot("alay", 14.08, [(14.04, (0, 2.1, 6.6), (0, 2.35, 0), 47, 0), (15.1, (0, 2.45, 4.9), (0, 2.7, 0), 46, 0)], "kizil2", (0, 0, 0), 9, (*CR, .25))
def _(m, t):
    act(m, t, snow, V(0, 0, 0), 0, "neutral", [(-.44, 1.36, .30), (.34, 1.42, .45)], idle=.4)
    lying_lever(m, m.hands[1], 1.0, .2)
    for i, (w, x, z, y) in enumerate(((baker, -1.55, .95, 1.75), (gent, 1.62, .9, -1.75), (fat, 1.8, -1.0, -1.1), (flat, -1.75, -.9, 1.15), (wash, -.9, -2.2, .5), (thin, .95, -2.2, -.5))):
        act(m, t, w, V(x, 0, z), y, "squint", [None, (.35, 2.2, .85)] if i % 2 else [(-.35, 2.2, .85), None], **laugh(t, i * 1.3, 1.2))
        if i < 4:
            finger(m, 1 if i % 2 else 0, V(-np.sign(x), .05, -z * .4))


@shot("saygin", 15.08, [(15.04, (-3.6, 2.5, -1.0), (-1.2, 2.3, 4.2), 50, 0), (17.05, (1.2, 2.5, -1.4), (.5, 2.4, 4.2), 48, 0)], "meclis", (0, 0, 3), 11, (.95, .62, .36, .10), base=HALL, lamp=(0, 5.5, .5, .5))
def _(m, t):
    n = .30 * max(0, sin((t - 15.6) * 2 * pi * 1.05)) * (t > 15.6)
    for i, (w, x) in enumerate(((sci1, -2.7), (sci2, -1.0), (prof, .75), (gent, 2.4))):
        act(m, t, w, HALL + V(x, 0, 4.95), pi + .05 * (i - 1.5), "smug" if i % 2 else "blink", [(-.28, 1.78, .45), (.28, 1.72, .45)], nod=n - .05, turn=.05 * sin(t + i))
    for i, x in enumerate((-2.2, .6, 2.2)):
        card(m, HALL + V(x, 1.525, 2.6), .7, .85, "letter", rot(.2 * i - .1) @ tilt(-pi / 2))
    candle(m, HALL + V(-.4, 1.51, 3.0), t)


@shot("tahta", 17.0, [(16.96, (.5, 3.1, 4.2), (-.12, 3.3, -7), 54, 0), (18.3, (.1, 3.2, 1.9), (-.1, 3.6, -7), 50, 0), (19.15, (-1.0, 3.7, -2.2), (-1.55, 4.3, -7.1), 46, -3)], "salon", (0, 2, -5), 10, (.95, .62, .36, .06), base=HALL, lamp=(.5, 5.4, -3.4, .75))
def _(m, t):
    u = ease(17.3, 17.95, t); tap = .10 * abs(sin(t * 8)) * (t > 18.3)
    fn, h, H = act(m, t, prof, HALL + V(1.75, .32, -5.35), -.25 - .55 * u, "talk", [(-.75 - .15 * u, 1.9 + .95 * u, .1 - .1 * u), (.44, 1.35, .3)], turn=.35 * (1 - .4 * u), nod=-.03)
    a = m.hands[0]; b = HALL + V(-1.05, 4.05, -6.95 + tap)
    tube(m, [a - unit(b - a) * .25, a, b], [.045, .04, .018], 80, 5, 8); m.ball(b, .05, 80, 4)
    for x in (-2.2, -.2, 2.6):
        act(m, t, (sci1, sci2, thin)[int(x > -1) + int(x > 1)], HALL + V(x, -1.05, -1.9), pi, "neutral", nod=-.1)


@shot("miasma", 19.08, [(19.04, (-1.2, 1.4, 7.2), (.2, 2.8, -4), 56, -3), (21.8, (.6, 1.6, 5.9), (0, 2.7, -3), 58, 4)], "pus", (0, 0, 0), 13, (*GREEN, .46), (.94, 1.03, .78, .35))
def _(m, t):
    u = t - 19.08
    ghost(m, V(.2 + .35 * sin(u * 1.6), 4.0 + .15 * sin(u * 3), -5.6 + 1.35 * u), 1.45 + .10 * u, t)
    s = ease(19.5, 19.9, t)
    act(m, t, wash, V(-1.25 - .15 * u, 0, 1.2), .35 + 2.2 * (1 - s), "yuck" if s > .4 else "shock", [(-.38, 1.8, .4), NOSE if s > .4 else (.5, 2.3, .4)], lean=-.10 * s, bank=.06 * sin(t * 9))
    s = ease(19.75, 20.15, t)
    act(m, t, flat, V(1.35 + .15 * u, 0, .9), -.4 - 2.2 * (1 - s), "yuck" if s > .4 else "surprised", [(-.42, 1.4, .2), NOSE] if s > .4 else None, bank=-.05 * sin(t * 8), lean=-.08 * s)
    act(m, t, kid, V(.15, 0, 1.0 + .3 * u), .1, "yuck", [None, (.03, 2.74, .68)], bob=.05 * abs(sin(t * 10)))
    miasma(m, V(0, .8, -1), (10, 1.8, 11), t, 54, .44, r=1.25)


@shot("tutsu", 21.75, [(21.7, (-1.5, 1.8, 6.6), (-.1, 2.25, 0), 52, 3), (24.65, (1.0, 2.1, 5.9), (-.1, 2.3, 0), 52, -3)], "kizil", (0, 0, 0), 10, (.80, .52, .44, .42), lamp=(-1.7, 1.6, .4, .9))
def _(m, t):
    u = t - 21.75
    sw = 1.05 * sin(u * 4.4)
    cough = max(0, sin(u * 15)) * (23.55 < t)
    fn, h, H = act(m, t, cen, V(.35, 0, -.2), .1 * sin(u * 2), "determined" if t < 23.5 else "yuck", [(-.42, 1.5, .35) if t < 23.5 else (-.08, 2.5, .72), (.82, 2.45, .75)], bank=-.07 * sin(u * 4.4), lean=.05 + .16 * cough, nod=.12 * cough)
    a = m.hands[1]; c = a + V(sin(sw) * .95, -cos(sw) * .95, .1)
    for d in (-1, 0, 1):
        tube(m, [a, c + V(.10 * d, .16, 0)], .012, 80, 2, 5)
    shape(m, c, [.02, .13, .19, .17, .19, .10, .03, .01], [-.20, -.18, -.02, .03, .05, .17, .24, .25], 80, 2, roll(sw), 17)
    m.air.emit(c[None], .30, .85, 6, .1)
    for j in range(16):
        v = (j + .5) / 16; tt = t - v * 1.5; s2 = 1.05 * sin((tt - 21.75) * 4.4)
        m.air.emit((V(.35 + .82, 2.45, .55) + V(sin(s2) * .95 + .3 * v, -cos(s2) * .95 + 1.7 * v, .1))[None], .12 + .52 * v, .55 * (1 - v), 5, v)
    p = V(-1.35, 0, .75)                                   # brazier
    shape(m, p, [.30, .42, .46, .44, .01], [.55, .75, 1.10, 1.12, 1.05], 80, 0, n=17)
    for j in range(3):
        a3 = j * 2.1 + .4; tube(m, [p + V(.45 * cos(a3), 0, .45 * sin(a3)), p + V(.25 * cos(a3), .7, .25 * sin(a3))], .04, 80, 0, 7)
    for j in range(6):
        f = 1 + .25 * sin(t * (9 + j) + j * 2)
        shape(m, p + V(.24 * cos(j * 1.05), 1.02, .24 * sin(j * 1.05)), [.02, .13, .15, .08, .001], [0, .10 * f, .24 * f, .48 * f, .75 * f], 102, 0, roll(.2 * sin(t * 5 + j)), 9)
    smoke(m, p + V(0, 1.6, 0), t, 1.5, 5, 30, 2.6, .8, .62)
    act(m, t, thin, V(2.0, 0, -2.6), -.5, "yuck", [None, NOSE], lean=.05)
    act(m, t, wash, V(-1.3, 0, -3.2), .4, "yuck", [NOSE, None][::-1])


SLAM = {(-9., -1, 0): 24.72, (-9., 0, 0): 24.98, (-9., 1, 0): 25.20, (-9., -1, 1): 24.85, (-9., 0, 1): 25.1, (-9., 1, 1): 25.38, (0., -1, 0): 25.55, (0., -1, 1): 25.62, (0., 0, 0): 26.22, (0., 0, 1): 25.78, (0., 1, 0): 25.95, (0., 1, 1): 26.05}
@shot("kepenk", 24.6, [(24.56, (-8.4, 8.0, 7.4), (-9.0, 8.1, 0), 58, 3), (25.35, (-5.0, 7.8, 6.8), (-5.4, 8.0, 0), 56, 0), (25.95, (.2, 7.2, 4.2), (0, 7.05, 0), 50, -2), (26.95, (.1, 7.1, 3.1), (0, 6.95, 0), 50, 0)], "pus", (-4, 6, 0), 13, (*GREEN, .30), (.95, 1.02, .82, .3), base=FACE, sd=.11)
def _(m, t):
    for (x, d, r), s in SLAM.items():
        P0 = FACE + V(x + d * 2.75, 6.75 + 3.35 * r, .20)
        c = (sat((t - s + .16) / .16)) ** 2
        b = .10 * abs(sin((t - s) * 24)) * np.exp(-(t - s) * 9) if t > s else 0
        for sd in (-1, 1):
            a = sd * (1.9 * (1 - c) + b)
            R = rot(a); hinge = P0 + V(sd * .72, 0, 0); w = .70
            q = hinge + R @ V(-sd * w / 2, 0, .05)
            col = (4, 1, 12, 9)[(int(x) // 9 + r * 2 + 1) % 4]
            B(m, q, (w, 2.25, .09), 80, col, R)
            for j in range(-4, 5):
                B(m, q + R @ V(0, j * .235, .055), (w * .74, .05, .05), 80, 16, R)
        if 0 < t - s < .5:
            m.air.powder(P0 + V(0, -.6, .3), (t - s) / .5, .55)
    if t < 26.24:
        act(m, t, baker, FACE + V(0, 4.25, -.02), 0, "yuck", [(-.62, 2.3, .75), (.62, 2.3, .75)] if t > 25.98 else [(-.5, 1.9, .5), (.5, 1.9, .5)], lean=.12, legs=False)
    miasma(m, FACE + V(-3, 5, 2.4), (22, 5, 3), t, 40, .26, r=1.3)


# ===================================================== III. THE MAN WITH THE MAP
@shot("inan", 26.92, [(26.88, (-.5, .8, 5.4), (0, 2.2, -2), 54, -3), (28.45, (-.2, 1.3, 4.3), (0, 2.75, -.4), 50, 0)], "pus", (0, 0, -1), 11, (*GREEN, .52), (.95, 1.02, .82, .3))
def _(m, t):
    u = t - 26.92
    stride(m, u, snow, V(0, 0, -4.7), 0, .74, 2.6, mood="determined", id="inan", nod=.02)
    miasma(m, V(0, 1.6, -5.5), (9, 3.4, 5), t, 60, .60, r=1.7)
    miasma(m, V(0, .4, -1), (9, .8, 8), t, 26, .30)


@shot("yakin", 28.42, [(28.38, (.25, 2.6, 3.9), (.12, 2.80, 0), 47, 0), (30.0, (.1, 2.7, 3.2), (.12, 2.74, 0), 47, 2)], "pus", (0, 0, 0), 9, (*GREEN, .40), (.97, 1.02, .86, .25))
def _(m, t):
    s = ease(28.75, 29.05, t); q = .17 * sin((t - 28.72) * 11) * sat((t - 28.72) * 5) * sat((29.5 - t) * 5)
    act(m, t, snow, V(0, 0, 0), 0, "neutral" if t < 28.6 else "blink" if t < 28.72 else "smug", [(-.3, 1.55, .5), (.3, 1.62, .5)], turn=q, nod=.02)
    ghost(m, V(1.45, 3.35 - .2 * s, -2.3), 1.0, t, "angry" if t < 29.0 else "sad", -.35)
    miasma(m, V(0, 1.2, -2.5), (8, 2, 4), t, 30, .34)


def walk3(m, t, lit):
    fn, h, H, q = stride(m, t - 29.9, snow, V(-6.3 + 5.3, 0, 8.6), pi, .74, 2.5, mood="determined", id="gez", hands=[None, (.52, 1.75, .45)] if lit else None)
    if lit:
        lantern(m, m.hands[1] + V(0, -.08, 0)); m.uniforms["lamp"] = (*(m.hands[1] + V(0, -.3, .1)), 1.5)
    return q
def w3(a, b):
    c = lambda t: (t, (.95, 1.75, 4.9 - 1.85 * (t - 29.9)), (-1.15, 2.2, 8.4 - 1.85 * (t - 29.9)), 52)
    return [c(a - .1), c((a + b) / 2), c(b + .1)]
shot("gece1", 29.92, w3(29.9, 30.4), "gece", (-1, 0, 7), 10, (.16, .22, .46, .25))(lambda m, t: walk3(m, t, True))
shot("gunduz", 30.4, w3(30.4, 30.8), "gun", (-1, 0, 7), 10)(lambda m, t: walk3(m, t, False))
shot("aksam", 30.8, w3(30.8, 31.4), "kizil2", (-1, 0, 6), 10, (*CR, .3))(lambda m, t: walk3(m, t, False))


@shot("kus", 31.4, [(31.36, (1.6, 8.5, 6.0), (-.2, 0, .1), 54, 6), (32.7, (.8, 14, 4.0), (-.1, 0, -2.9), 56, 0), (34.0, (.4, 20, .5), (0, 0, -6.0), 58, -6)], "gece", (0, 0, -8), 26, (.14, .20, .44, .12), sd=.22)
def _(m, t):
    fn, h, H, q = stride(m, t - 31.4, snow, V(-.6, 0, .6), pi, .85, 2.6, mood="determined", id="kus", hands=[None, (.55, 1.8, .55)])
    lantern(m, m.hands[1] + V(0, -.08, 0)); m.uniforms["lamp"] = (*(m.hands[1] + V(0, .1, -.3)), 6.5)
    pump(m, PUMP, PYAW)
    for x, z, a in ((-3.6, -9.5, 1.2), (3.6, -13, -1.2), (-3.5, -18, 1.4)):
        act(m, t, (widow, wash, flat)[int(-z) % 3], V(x, 0, z), a, "sad", nod=.3)


def knock(k, name, a, b, w=None):
    x, c = DOORS[k]
    @shot(name, a, [(a - .05, (x + 2.1, 2.7, 5.6), (x - .15, 2.35, .3), 48), (b + .05, (x + 1.95, 2.65, 5.0), (x - .15, 2.35, .3), 48)], ("gun", "kizil2", "gece")[k], (x, 2, 0), 10, ((.5, .5, .5, 0), (*CR, .2), (.16, .22, .46, .2))[k], base=FACE, lamp=(x, 4.0, 1.4, (0, 0, .9)[k]))
    def _(m, t):
        o = FACE + V(x, 0, 0)
        kn = .20 * abs(sin((t - a) * 26)) * (t < a + .22)
        op = ease(a + .02, a + .26, t) if w else 0
        act(m, t, snow, o + V(-.55, .1, 1.75), pi - .25, "neutral", [(-.62, 2.35, .92 + kn), (.35, 1.4, .3)] if not w else [(-.30, 1.55, .55), (.30, 1.7, .55)], turn=.1)
        if w:
            card(m, m.hands[1] + V(.1, .1, -.05), .7, .55, "letter", rot(pi - .25) @ tilt(-.6))
            B(m, o + V(0, 1.85, .46), (1.72, 3.7, .04), 80, 16)
            dw = 1.7 * (1 - .95 * op); B(m, o + V(-.85 + dw / 2, 1.85, .52), (dw, 3.68, .12), 80, c)   # swings inward
            if op > .7:
                act(m, t, w, o + V(.12, .12, .72), .12, "sad", [(-.2, 1.7, .5), (.2, 1.66, .5)], nod=.12)
    return _
knock(0, "kapi1", 33.95, 34.17); knock(1, "kapi2", 34.17, 34.4); knock(2, "kapi3", 34.4, 35.08, flat)


@shot("yas", 35.08, [(35.04, (18.3, 2.4, 7.6), (18.0, 2.35, .6), 48, 0), (36.6, (18.2, 2.5, 6.4), (17.95, 2.45, .6), 46, 0)], "gece", (18, 2, 0), 10, (.20, .24, .42, .32), base=FACE, lamp=(19.6, 3.4, 2.4, .55))
def _(m, t):
    o = FACE + V(18, 0, 0)
    n = ease(35.3, 35.9, t)
    act(m, t, widow, o + V(.55, .12, .95), -.45, "sad", [(-.12, 1.95, .55), (.14, 1.9, .55)], nod=.32 + .06 * sin(t * 5), bob=.02 * sin(t * 9))
    act(m, t, snowh, o + V(-1.0, .1, 1.35), .95, "sad", [(-.30, 1.30, .50), (.30, 1.30, .50)], nod=.12 + .30 * n, lean=.08 * n)
    c = m.chest + rot(.95) @ V(0, -.78, .34)
    s2 = snow.spec
    R = rot(.95) @ tilt(1.25)                              # his hat, held over the heart
    q = lathe([.462, .452, .447, .46, .492, .51, .47, .01], [.0, .12, .32, .56, .75, .80, .835, .84], 33) * .52
    m.add(q @ R.T + c, 80, 12); shape(m, c, [.01, .355, .36, .01], [-.02, -.02, .02, .03], 80, 12, R)
    r = np.random.default_rng(6).random((150, 3))
    y = (r[:, 1] * 8 - t * 9 * (.8 + .4 * r[:, 0])) % 8
    for a in range(3):
        m.air.emit(FACE + np.stack((14 + 7 * r[:, 0], y + .10 * a, .6 + 5 * r[:, 2]), 1), .016, .5, 7, r[:, 0])


# ---- the map stage. Bars: thin black strokes that later grow into towers.
SP = sorted(SPOTS, key=lambda s: s[4])
def bars(m, grow, lift=0., color=16, sink=False):
    """grow(i, distance) gives 0..1 progress. lift turns strokes into a skyline."""
    v, idx = [], []
    for i, (p, a, d, n, dist) in enumerate(SP):
        g = grow(i, dist)
        if g <= 0:
            continue
        R = rot(a)
        if sink:
            for j in range(n):
                y = .09 + .17 * j - (1 - g) * n * .17
                if y > -.05:
                    B(m, MAP + p + d * .10 + up * y, (.25, .15, .25), 80, color, R)
            continue
        for j in range(n):
            gg = sat(g * n - j)
            if gg <= 0:
                break
            flat_, tall = p + d * (.03 + .088 * j), p + d * .10
            q = lerp(flat_, tall, lift) + up * (.03 + lift * (.17 * j + .06))
            s = lerp(V(.29, .05, .058), V(.25, .15, .25), lift)
            if lift > .02:
                hot = 1.
            B(m, MAP + q + up * (1 - gg) * .5 * lift, s * V(1, 1, 1) * (.35 + .65 * gg), 80, color if (lift < .5 or dist > 2.9 or j % 1) else color, R)


HANDK = replace(snow.spec)
def giant_hand(m, tip, t, lift=0.):
    """Snow's writing hand in the map's scale."""
    from engine.characters import _material
    st, slot = _material(m, HANDK, None)
    d = unit(V(.42, .82, .50)); tip = np.asarray(tip, float) + up * lift
    pencil(m, tip, d, 3.0)
    g = tip + d * .92
    m.ball(g + V(.24, -.02, .20), (.42, .36, .40), 19, slot, rot(.6), 25, 17)
    for j, (x, y, z) in enumerate(((-.05, .02, .12), (.02, -.14, .10), (.12, -.24, .16))):
        a = g + V(.38, -.02 - .09 * j, .26); b = g + V(x, y, z)
        tube(m, bez(a, (a + b) / 2 + V(-.10, .14, .08), b, 9), [.115] * 7 + [.10, .06], 19, slot, 11)
    tube(m, bez(g + V(.40, .06, .05), g + V(.12, .24, -.14), g + V(-.02, .06, -.09), 9), [.12] * 7 + [.10, .06], 19, slot, 11)
    w = g + V(.55, .0, .48)
    tube(m, [w, w + V(.20, .02, .17)], .47, 80, 3, 17)
    tube(m, [w + V(.12, .02, .10), w + V(1.4, .5, 1.25), w + V(4.2, 1.7, 3.9)], [.50, .62, .80], 7, slot, 19)


LINES = [37.42, 37.68, 38.08, 38.40, 38.72, 39.0, 39.28, 39.52, 39.76]
CS = [V(-1.55 + .0 * i, 0, 1.17) for i in range(9)]
def written(m, t):
    # nine strokes along the south frontage, each finished on a word
    d = V(cos(-.20), 0, sin(-.20)); nrm = V(-sin(-.20), 0, cos(-.20))
    out = []
    o = V(-1.62, 0, .80)
    for i, s in enumerate(LINES):
        a = o + d * (.42 * (i // 3)) + nrm * (.11 * (i % 3))
        out.append((a, a + d * .30, s))
    tip = None
    for a, b, s in out:
        g = sat((t - s + .16) / .16)
        if g > 0:
            c = lerp(a, b, g)
            B(m, MAP + (a + c) / 2 + up * .025, (max(.01, np.linalg.norm(c - a)), .03, .052), 80, 16, rot(.20))
            tip = c
    i = next((k for k, x in enumerate(out) if t < x[2]), len(out) - 1)
    a, b, s = out[i]
    prev = out[i - 1][1] if i else a + V(1.2, 0, 1.2)
    if t < s - .16:
        s0 = out[i - 1][2] if i else s - .9
        f = ease(s0, s - .16, t); p = lerp(prev, a, f); h = .16 * sin(pi * f) + (0 if i else .5 * (1 - f))
    else:
        p = lerp(a, b, sat((t - s + .16) / .16)); h = 0
    if t > out[-1][2]:
        h = .5 * ease(out[-1][2], out[-1][2] + .4, t)
    return MAP + p + up * .03, h


def map_draw(m, t):
    bars(m, lambda i, d: float(i % 3 == 0 and d > 2.4 or i % 7 == 1 and d > 1.7), 0)
    tip, h = written(m, t)
    giant_hand(m, tip, t, h)
shot("harita1", 36.55, [(36.5, (-3.4, 5.4, 5.4), (-.3, 0, .5), 52, -7), (38.1, (-3.0, 3.6, 4.2), (-.8, 0, .8), 50, -3)], "harita", (0, 0, 0), 9, base=MAP, lamp=(3.4, 3.2, -2.4, .55), ink=2.4)(map_draw)
shot("harita2", 38.02, [(37.98, (-2.6, 1.25, 2.9), (-1.35, .15, .9), 42, -5), (40.4, (-1.6, 1.5, 3.2), (-.95, .12, .85), 42, 2)], "harita", (0, 0, 0), 9, base=MAP, lamp=(3.4, 3.2, -2.4, .55), ink=2.4)(map_draw)


LAMP = V(1.72, 1.41, -.45)
def desk_items(m, t, on=1.):
    p = STUDY + LAMP
    shape(m, p, [.22, .24, .20, .07, .06, .15, .19, .15, .06], [0, .05, .09, .14, .30, .38, .48, .58, .62], 80, 2, n=19)
    shape(m, p, [.09, .16, .15, .08, .065, .065], [.62, .78, .92, 1.08, 1.20, 1.34], 80, 21 if on > .5 else 27, n=17)
    if on > .5:
        m.air.emit((p + V(0, .9, 0))[None], .85, .30, 6, .2)
def map_strokes(m):
    k = 2.3 / MW; o = STUDY + V(0, 1.44, .2)
    for i, (p, a, d, n, dist) in enumerate(SP):
        for j in range(n):
            B(m, o + (p + d * (.03 + .088 * j)) * k, (.056, .008, .011), 80, 16, rot(a))


NIGHTY = (.12, .17, .36)
@shot("oda", 40.45, [(40.4, (-3.3, 3.9, 5.2), (.3, 2.3, -1.2), 54, 0), (42.1, (-1.9, 3.3, 4.5), (.1, 2.15, -1.0), 50, 0)], "oda", (0, 1, 0), 9, (*NIGHTY, .10), base=STUDY, lamp=(1.72, 2.5, -.2, 1.55))
def _(m, t):
    u = ease(41.5, 42.2, t)
    desk_items(m, t); map_strokes(m)
    act(m, t, snowh, STUDY + V(-.1, 0, -1.85), .05, "neutral" if t < 41.9 else "determined", [lerp(V(-.42, 1.5, .1), V(-.95, 1.52, .95), u), lerp(V(.12, 2.42, .60), V(.80, 1.52, .95), u)], lean=.06 + .42 * u, nod=.22 + .30 * u, bob=-.05 * u)


@shot("egil", 42.05, [(42.0, (.75, 1.95, 2.35), (.0, 2.55, -1.2), 54, 4), (43.65, (.35, 1.72, 1.75), (.0, 2.35, -1.0), 52, 0)], "oda", (0, 1, 0), 9, (*NIGHTY, .10), base=STUDY, lamp=(1.72, 2.5, -.2, 1.55))
def _(m, t):
    u = ease(42.05, 42.6, t); s = .30 * sin((t - 42.6) * 4.2) * (t > 42.6)
    desk_items(m, t); map_strokes(m)
    act(m, t, snowh, STUDY + V(-.05, 0, -1.75), 0, "determined", [(-.95, 1.52, .95), (.80, 1.52, .95)], lean=.42 + .16 * u, nod=.40 + .10 * u, bob=-.05, turn=s * .6, gaze=(s * 1.6, -.9))


@shot("don", 43.66, [(43.6, (.05, 2.35, 1.35), (0, 2.62, -1.0), 44, 0), (43.98, (.04, 2.42, .95), (0, 2.66, -1.0), 44, 0), (44.95, (.02, 2.46, .62), (0, 2.68, -1.0), 44, -3)], "buz", (0, 1, 0), 9, (.30, .52, .86, .16), (.70, .95, 1.36, .62), base=STUDY, sd=.07)
def _(m, t):
    k = .012 * sin(t * 62) * (t > 43.95)
    act(m, t, snowh, STUDY + V(k, 0, -1.55), 0, "surprised" if t < 43.92 else "shock", [(-.95, 1.52, .75), (.80, 1.52, .75)], lean=.16, nod=.05 - .12 * ease(43.7, 43.95, t), idle=0)
    g = ease(43.95, 44.5, t)
    r = np.random.default_rng(8).random((90, 4)); y = (r[:, 1] * 3 - (t - 43.6) * .5) % 3
    m.air.emit(STUDY + np.stack((r[:, 0] * 3 - 1.5, 1.2 + y, -.9 + 1.4 * r[:, 2]), 1), .008 + .020 * r[:, 3], .85 * g, 0, r[:, 3])
    h = STUDY + V(0, 2.95, -1.05)
    for j in range(9):                                     # icicles on the brow and nose
        x = (j - 4) * .10
        shape(m, h + V(x, .30 - .9 * x * x, .50 - .7 * x * x), [.003, .022, .034, .02], [-.15 * g * (1 + .5 * sin(j * 5)) - .01, -.06 * g, 0, .03], 80, 17, n=7)
    u = np.linspace(0, 1, 14); q = (u + t * .9) % 1
    m.air.emit(h + np.stack((.1 * np.sin(q * 9), -.25 + .1 * q, .55 + .6 * q), 1), .06 + .16 * q, .4 * (1 - q) * g, 2, q)


def center_pump(m, t, g, s=.62):
    if g > 0:
        k = g + .22 * sin(pi * g) * (g < 1)
        pump(m, MAP + V(0, 0, 0), -.1, .1 * sin(t * 6), s * k)


@shot("kule", 44.95, [(44.9, (3.2, 11.5, 6.6), (0, 0, .2), 50, 10), (46.6, (-2.6, 8.4, 6.6), (0, .2, 0), 48, 2), (48.1, (-4.1, 4.6, 5.0), (0, .5, 0), 48, -4)], "harita", (0, 0, 0), 9, base=MAP, lamp=(0, 2.6, 0, .25), sd=.24, ink=2.)
def _(m, t):
    bars(m, lambda i, d: 1., ease(45.35, 47.6, t) if False else 0) if t < 45.3 else None
    if t >= 45.3:
        lift = ease(45.3, 46.5, t)
        bars(m, lambda i, d: 1., lift)
    k = ease(46.2, 47.0, t); m.uniforms["pulse"] = (0, MAP[2], 3.1, .75 * k)
    m.uniforms["mist"] = (.30, .13, .15, .74 * ease(46.6, 47.3, t))


@shot("halka", 48.05, [(48.0, (1.9, 3.2, 4.4), (0, .7, 0), 48, 4), (49.3, (.5, 1.9, 2.9), (0, 1.0, 0), 46, 0)], "harita", (0, 0, 0), 9, (.30, .13, .15, .78), base=MAP, lamp=(0, 2.4, 1.2, .5), ink=2.)
def _(m, t):
    bars(m, lambda i, d: 1., 1.)
    center_pump(m, t, ease(48.08, 48.36, t))
    k = (t - 48.05) * 1.6 % 1
    m.uniforms["pulse"] = (0, MAP[2], 3.2 * (1 - k) + .5, .9)


@shot("pompa", 49.26, [(49.2, (1.15, 1.25, 1.3), (2.75, 1.75, -2.4), 48, 0), (50.1, (1.35, 1.2, .8), (2.72, 1.7, -2.4), 48, 0)], "gece", (2, 0, -2), 9, (.14, .20, .44, .16), lamp=(1.2, 3.0, .4, 1.9))
def _(m, t):
    pump(m, PUMP, PYAW, .02 * sin(t * 3), water=.9, t=t)
    A = rot(PYAW)
    bucket(m, PUMP + A @ V(0, .22, .80), seed=1)
    m.air.emit(PUMP + A @ V(0, .62, .80) + np.random.default_rng(int(t * 30)).normal(size=(12, 3)) * [.10, .06, .10], .035, .8, 4, .5)
    miasma(m, PUMP + V(0, .1, 1), (5, .6, 4), t, 18, .22)


@shot("kume", 50.04, [(50.0, (-5.2, 1.5, 4.3), (0, .8, 0), 46, 0), (51.75, (-3.0, 1.9, 5.6), (0, .85, 0), 44, 0)], "kizil2", (0, 0, 0), 9, (.80, .22, .20, .30), base=MAP, lamp=(0, 1.6, 0, 1.2), ink=2.)
def _(m, t):
    bars(m, lambda i, d: 1., 1.); center_pump(m, t, 1., .74)
    m.uniforms["pulse"] = (0, MAP[2], 3.1 + .2 * sin(t * 9), 1.)
    m.air.emit(MAP + np.random.default_rng(2).normal(size=(20, 3)) * [1.6, .5, 1.6] + V(0, .6, 0), .8, .10 + .04 * sin(t * 9), 6, .4)


# ===================================================== IV. THE BREWERY
@shot("tuhaf", 51.7, [(51.65, (.0, 2.4, 3.6), (.55, 2.75, -1.2), 48, 0), (53.3, (.25, 2.5, 2.9), (.75, 2.8, -1.2), 47, 2)], "kizil2", (1, 0, -1), 10, (*CR, .2))
def _(m, t):
    k = ease(52.25, 52.5, t)
    act(m, t, snow, V(.55, 0, -1.2), -.05, "neutral" if t < 52.2 else "smug", [(-.35, 1.45, .45), (.10, 2.36, .62)], turn=.55 * k, nod=.05, bank=.05 * k, gaze=(k, 0))
    pump(m, PUMP, PYAW)
    if t > 52.3:                                          # an inked question over the hat
        s = ease(52.3, 52.5, t); o = V(-.24, 3.55, -.55)
        a = np.linspace(-2.6, 1.35, 15)
        pts = np.stack((.19 * np.sin(a + .5), .30 + .19 * np.cos(a + .5), 0 * a), 1)
        pts = np.r_[pts, [[.02, .02, 0], [0, -.10, 0]]] * s
        tube(m, o + pts, .055 * s, 80, 11, 9); m.ball(o + V(0, -.30 * s, 0), .075 * s, 80, 11)


@shot("tabela", 53.24, [(53.2, (-1.4, 2.0, -.4), (2.9, 2.2, -4.2), 54, 0), (54.1, (-2.6, 3.0, -3.0), (5.6, 4.4, -9.0), 58, 2), (56.0, (-3.4, 3.4, -5.6), (6.2, 4.6, -10.6), 62, 0)], "kizil", (3, 0, -7), 15, (*CR, .16), sd=.22)
def _(m, t):
    pump(m, PUMP, PYAW)
    for i, (w, x, z) in enumerate(((b1, 4.2, -9.3), (b4, 3.6, -13.2))):
        act(m, t, w, V(x, 0, z), -1.1 - .3 * i, "smile", [(-.30, 1.45, .45), (.45 + .1 * sin(t * 9), 2.95, .3)] if i == 0 else [(-.35, 1.4, .4), (.35, 1.4, .4)])
    smoke(m, V(10.3, 18.5, -7.8), t, 2., 5, 24, 3., 1.2, .5); smoke(m, V(10.3, 18.5, -13.8), t + .7, 2., 5, 24, 3., 1.2, .5)


TEAM = [(b1, -4.9), (b2, -3.4), (b3, -1.95), (b4, -.35), (b5, 1.2), (b1, 2.7)]
def flex(m, t, w, p, yaw, i, mood="smile"):
    k = abs(sin(t * 5 + i))
    if i % 3 == 0:
        h = [(-.72, 2.30 + .12 * k, .25), (.72, 2.30 + .12 * k, .25)]
    elif i % 3 == 1:
        h = [(-.42, 1.35, .25), (.55, 2.55 + .18 * k, .45)]
    else:
        h = [(-.36, 1.4, .40), (.36, 1.4, .40)]
    act(m, t, w, p, yaw, mood, h, bob=.05 * k, bank=.04 * sin(t * 5 + i), nod=-.05)
    if i % 3 == 1:
        mug(m, m.hands[1] + V(-.13, -.12, .05), eye3, 1.1)


@shot("isci", 55.95, [(55.9, (-5.2, 2.5, 5.4), (-4.3, 2.4, 0), 50, 0), (57.65, (.2, 2.6, 5.2), (.2, 2.6, 0), 50, 0)], "bira", (-1, 0, 0), 12, (.98, .62, .26, .12), base=BREW, lamp=(0, 5.6, 2.2, .85), sd=.2)
def _(m, t):
    for i, (w, x) in enumerate(TEAM):
        flex(m, t, w if i != 5 else replace(b3, spec=replace(b3.spec, name="Tom2", body="#b8475f")), BREW + V(x, 0, .4 - .5 * (i % 2)), -.05 * x, i)
    smoke(m, BREW + V(-5.9, 5.8, -3.3), t, 1.3, 2, 18, 2, .5, .3)


@shot("sifir", 57.6, [(57.55, (.4, 2.6, 5.6), (1.6, 3.4, -4.8), 52, 0), (58.3, (1.2, 3.1, 3.2), (1.72, 3.75, -4.8), 47, -2), (59.55, (1.5, 3.3, 2.2), (1.75, 3.85, -4.8), 45, 0)], "bira", (1.5, 0, -2), 11, (.98, .62, .26, .10), base=BREW, lamp=(1.4, 5.2, -1.6, 1.1))
def _(m, t):
    j = lambda i: .35 * abs(sin((t - 58.0) * 7 + i * .8)) * (t > 58.0)
    for i, (w, x) in enumerate(((b4, .15), (b5, 1.65), (b3, 3.2))):
        act(m, t, w, BREW + V(x, -.75, -2.6), -.05 + .05 * i, "smile" if t < 57.95 else "squint", [(-.62, 2.85, .2), (.62, 2.85, .2)] if t > 57.9 else [(-.35, 1.4, .4), (.35, 1.4, .4)], bob=j(i), nod=-.08, feet=None)


@shot("susuz", 59.55, [(59.5, (-.3, 2.3, 4.7), (-1.5, 2.6, 0), 46, 3), (61.8, (-.9, 2.5, 3.6), (-1.5, 2.7, 0), 46, -1)], "bira", (-1.5, 0, 0), 9, (1., .60, .25, .14), base=BREW, lamp=(-.2, 4.2, 2.2, .7))
def _(m, t):
    w = sin((t - 59.6) * 5.2); k = ease(60.75, 61.0, t)
    act(m, t, b2, BREW + V(-1.5, 0, 0), .15, "sick" if t < 61.2 else "sad", [(-.40, 1.3, .3), (lerp(.26 * w, .12, k), lerp(3.12, 2.35, k), lerp(.62, .60, k))], bob=-.05, lean=.08, nod=.08 * (1 - k) - .1 * k, turn=.08 * w)
    barrel(m, BREW + V(.35, 0, -.6)); barrel(m, BREW + V(-3.2, 0, -.8))
    act(m, t, b4, BREW + V(-4.0, 0, -1.3), .9, "sad", nod=.2)
    smoke(m, BREW + V(-2.3, .8, -1.6), t, 1.5, 2, 24, 2.8, .6, .4)


@shot("gec", 61.78, [(61.7, (-.3, 1.9, 4.6), (1.25, 2.0, -2.4), 54, 2), (63.95, (-.5, 2.0, 4.9), (1.0, 2.1, -2.4), 54, -1)], "gun", (1, 0, -2), 13, (.9, .8, .62, .12))
def _(m, t):
    pump(m, PUMP, PYAW, .0, water=.45 if sin(t * 3) > -.4 else None, t=t)
    bucket(m, PUMP + rot(PYAW) @ V(0, .22, .80), seed=1)
    u = t - 61.78
    k = ease(62.3, 62.6, t) * (1 - ease(63.6, 63.9, t))
    wv = .20 * sin(t * 13)
    for i, (w, x, z) in enumerate(((b1, .95, -3.6), (b2, -.55, -4.9))):
        stride(m, u + i * .2, w, V(x + .0, 0, z), -.06, .66, 2.35, mood="smug" if i == 0 else "smile", id=f"gec{i}", turn=(.55 + (.22 * sin(t * 13) if i == 0 else 0)) * k, hands=[None, (lerp(.55, .85, k) + wv * k, lerp(1.45, 2.45, k), .35)] if i == 0 else None)


@shot("bardak", 63.9, [(63.85, (-1.0, 2.0, 3.5), (-1.6, 1.7, 0), 48, 4), (64.7, (-1.5, 2.4, 3.6), (-1.6, 2.45, 0), 48, 0), (65.85, (-1.55, 2.5, 2.7), (-1.6, 2.6, 0), 48, -3)], "bira", (-1.6, 0, 0), 9, (1., .62, .26, .10), base=BREW, lamp=(-1.2, 4.6, 2.2, .9), sd=.12)
def _(m, t):
    hit = 64.92
    k = ease(64.45, 64.9, t); r = .05 * np.exp(-max(0, t - hit) * 6) * sin(max(0, t - hit) * 40)
    a = BREW + V(-2.75, 0, 0); b = BREW + V(-.45, 0, 0)
    y = lerp(1.7, 2.55, k)
    act(m, t, b2, a, .62, "smile" if t < hit else "squint", [None, (lerp(.55, .43, k), y, .95 + r)], lean=.05)
    mug(m, m.hands[1] + V(.13, -.17, .02), rot(pi) @ roll(.0), 1.15)
    act(m, t, b1, b, -.62, "smile" if t < hit else "squint", [(-lerp(.55, .43, k), y, .95 + r), None], lean=.05)
    mug(m, m.hands[0] + V(-.13, -.17, .02), eye3, 1.15)
    q = BREW + V(-1.6, 2.72, .72); age = t - hit
    if 0 < age < .8:
        rr = np.random.default_rng(3).random((34, 4)); an = rr[:, 0] * 2 * pi
        m.air.emit(q + np.stack((np.cos(an) * 1.6 * age * rr[:, 1], (1.2 + 2.2 * rr[:, 2]) * age - 5 * age * age, np.sin(an) * age), 1), .05 * (1 + rr[:, 3]) * (1 - age), .95, 0, rr[:, 3])
    barrel(m, BREW + V(-1.6, 0, -1.4), eye3, 1.25)
    act(m, t, b4, BREW + V(-1.6, 0, -2.6), 0, "squint", [(-.6, 2.7, .2), (.6, 2.7, .2)], bob=.1 * abs(sin(t * 7)))


@shot("kuyu", 65.8, [(65.75, (3.9, 3.7, 6.2), (4.45, 1.75, -.6), 54, -3), (67.0, (3.6, 3.2, 5.4), (4.4, 1.8, -.6), 54, 0), (68.45, (3.4, 3.0, 5.0), (4.35, 1.85, -.6), 53, 2)], "bira", (3.6, 0, -.6), 9, (.95, .72, .45, .06), base=BREW, lamp=(2.2, 4.4, 1.8, .7))
def _(m, t):
    u = ease(65.9, 67.1, t); o = BREW + WELL
    y = lerp(.72, 1.75, u)
    b = o + V(0, y, .0)
    tube(m, [b + up * .72, o + V(0, 2.85, 0)], .03, 80, 15, 7)
    bucket(m, b, eye3, 99, 0, 1.12)
    a = u * 17
    c = o + V(1.42, 2.85, 0)
    tube(m, [o + V(1.3, 2.85, 0), c, c + V(0, .34 * cos(a), .34 * sin(a)), c + V(.28, .34 * cos(a), .34 * sin(a))], .035, 80, 0, 7)
    W = o + V(2.05, 0, .15); g = c + V(.2, .34 * cos(a), .34 * sin(a)); yw = -1.25
    act(m, t, b5, W, yw, "smile", [None, None] if False else [tuple(rot(-yw) @ (g - W)), (.45, 1.5, .4)][::-1] if False else [(-.35, 1.45, .4), tuple(rot(-yw) @ (g - W))], lean=.08, bob=.05 * sin(a))
    act(m, t, b4, o + V(-1.95, 0, -.1), 1.15, "smile", [(-.35, 1.5, .5), (.35, 1.5 + .5 * ease(67.1, 67.5, t), .7)], nod=.12)
    r = np.random.default_rng(9).random((14, 4)); s = np.maximum(0, np.sin(t * 5 + r[:, 0] * 9)) ** 3
    m.air.emit(b + np.stack((r[:, 1] - .5, .5 + .8 * r[:, 2], r[:, 3] * .5), 1) * [.9, 1, 1], .045 * s, .9 * u, 0, r[:, 0])
    for j in range(5):
        q = (t * 1.4 + j / 5) % 1
        m.air.emit((b + V(.24 * cos(j * 2), -q * .8, .24 * sin(j * 2)))[None], .035, .9 * (1 - q), 7, .3)


# ===================================================== V. THE VERDICT
def council(m, t, moods, fold=0., lean_=0.):
    T = HALL + V(0, 0, 4.95)
    for i, (w, x) in enumerate(((off2, -1.75), (off1, 0), (off3, 1.75))):
        cross = [(.16, 1.72, .50), (-.16, 1.62, .54)]
        act(m, t, w, T + V(x, 0, .05 * (i == 1)), pi + .10 * (1 - i), moods[i], cross if fold else [(-.45, 1.56, .75), (.45, 1.56, .75)], lean=.05 + .28 * lean_ * (1 - fold), nod=.06 + .30 * lean_ * (1 - fold), turn=(.14 * sin(t * 7 + i) if fold else 0))


def rolled_map(m, u, c):
    """Unrolls across the council table from Snow's side (-z) to the officials (+z)."""
    L, W = 2.5, 2.5
    y0 = c[1] + 1.525
    n = 25
    s = np.linspace(0, 1, n); k = .04 + .96 * u
    z = c[2] - L / 2 + np.minimum(s, k) * L
    a = np.maximum(0, s - k) * L / .11
    zz = z + .11 * np.sin(np.minimum(a, 16)) ; yy = y0 + .11 * (1 - np.cos(np.minimum(a, 16)))
    q = np.zeros((n, 2, 3)); uvs = np.zeros((n, 2, 3))
    for j, x in enumerate((-.5, .5)):
        q[:, j] = np.stack((c[0] + x * W + 0 * s, yy, zz), 1)
        for i in range(n):
            a0 = uv("map", .5 - x, s[i])
            uvs[i, j] = (a0[0], a0[1], 1.)
    nn = np.zeros_like(q); nn[..., 1] = 1.
    m.add(q, 95, 0, n=nn, uv=uvs, closed=False)
    kk = W / MW
    if u > .98:
        for i, (p, a, d, cnt, dist) in enumerate(SP):
            for j in range(cnt):
                r = (p + d * (.03 + .088 * j)) * kk
                B(m, V(c[0] - r[0], y0 + .015, c[2] - r[2]), (.062, .010, .013), 80, 16, rot(a))


@shot("serdi", 68.42, [(68.36, (.95, 3.5, 6.3), (0, 2.35, 1.0), 50, 0), (70.2, (.88, 3.8, 5.9), (0, 2.1, 1.2), 50, 0), (71.35, (.5, 5.3, 5.3), (0, 1.55, 2.2), 54, 0)], "meclis", (0, 0, 2.5), 11, (.95, .62, .36, .08), base=HALL, lamp=(0, 5.2, 1.2, .8))
def _(m, t):
    u = ease(70.28, 70.95, t)
    a = ease(68.5, 69.4, t)
    council(m, t, ("neutral", "determined", "neutral") if t < 70.6 else ("surprised", "determined", "surprised"), 0, ease(70.6, 71.1, t))
    if t < 71.0:
        hz = lerp(.62, 1.10, u)
    else:
        hz = 1.10
    act(m, t, snowh, HALL + V(.0, 0, .85), 0., "determined", [(-.92, lerp(1.95, 1.60, a), hz), (.92, lerp(1.95, 1.60, a), hz)], lean=.10 + .20 * u, nod=.2)
    rolled_map(m, u, HALL + V(0, 0, 3.05))
    candle(m, HALL + V(-2.6, 1.51, 3.2), t); candle(m, HALL + V(2.6, 1.51, 3.2), t + 1)


@shot("itiraz", 71.3, [(71.25, (.55, 2.4, 1.7), (0, 2.45, 5), 50, -2), (72.5, (.1, 2.45, 2.2), (0, 2.5, 5), 48, 0)], "meclis", (0, 0, 3), 9, (.95, .62, .36, .08), base=HALL, lamp=(0, 5.2, 1.2, .8))
def _(m, t):
    s = t > 72.0
    council(m, t, ("smug", "determined" if not s else "sad", "yuck" if not s else "neutral"), 1)
    rolled_map(m, 1., HALL + V(0, 0, 3.05))


@shot("cikti", 72.42, [(72.36, (4.6, 1.0, 2.4), (2.2, 2.3, -2.2), 54, -5), (73.6, (2.3, .95, 2.9), (1.95, 2.7, -2.2), 55, 0), (75.1, (.9, 1.1, 3.9), (2.0, 2.95, -2.2), 57, 4)], "kizil2", (2, 0, -2), 11, (*CR, .22), sd=.2)
def _(m, t):
    off = 73.32; u = ease(off, 73.95, t); A = rot(PYAW)
    S0 = PUMP + V(-1.05, -.16, .85); yw = .55
    if t < off:
        pump(m, PUMP, PYAW, -.06 * sin(t * 30) * (t > 72.7))
        g = handle_path(PUMP + A @ (PIVOT + V(.10, 0, 0)), A, 0.)[-3]
        loc = rot(-yw) @ (g - S0)
        act(m, t, snow, S0, yw, "determined", [tuple(loc + V(-.15, .35, 0)), tuple(loc)], lean=.22, nod=.1)
    else:
        pump(m, PUMP, PYAW, None)
        act(m, t, snow, S0, lerp(yw, .1, u), "determined" if t < 74.1 else "smile", [(-.44, 1.35, .25), (lerp(.75, .95, u), lerp(1.6, 3.05, u), lerp(.8, .35, u))], nod=-.10 * u, lean=-.05 * u)
        lying_lever(m, m.hands[1], lerp(.0, -1.0, u), lerp(PYAW, .0, u))
        sparks(m, PUMP + A @ PIVOT, t - off, 26)
    for i, (w, x, z, y) in enumerate(((gent, -.6, -3.7, .7), (fat, .75, -4.7, .35), (thin, 4.3, -4.2, -.7), (baker, -1.6, -2.6, 1.0))):
        k = ease(off + .1 + .13 * i, off + .4 + .13 * i, t)
        act(m, t, w, V(x, 0, z), y, "smug" if k < .5 else "surprised", [(-.45 - .1 * k, 1.35 + 1.1 * k, .4), (.45 + .1 * k, 1.35 + 1.0 * k, .4)], nod=-.18 * k, lean=-.10 * k)


@shot("koku", 75.1, [(75.05, (-.9, 1.7, 5.2), (1.6, 2.3, -2), 56, 0), (78.0, (.8, 2.0, 4.6), (1.1, 2.7, -2), 54, 0)], "pus", (1, 0, -1), 13, (*GREEN, .40), (.95, 1.02, .82, .32))
def _(m, t):
    pump(m, PUMP, PYAW, None)
    ghost(m, V(1.2 + .3 * sin(t * 1.3), 5.0 + .15 * sin(t * 2.6), -4.6), 1.45, t, "happy" if t < 76.75 else "angry" if t < 76.7 else "happy")
    for i, (w, x, z, y) in enumerate(((baker, -1.6, .2, .55), (gent, -.55, -1.1, .3), (flat, .75, .1, -.1))):
        act(m, t, w, V(x, 0, z), y, "yuck", [None, NOSE], turn=.10 * sin(t * 3 + i), bank=.04 * sin(t * 4 + i), nod=.03)
    miasma(m, V(0, .8, -1), (10, 1.6, 9), t, 46, .40, r=1.2)


@shot("dustu", 78.0, [(77.95, (-3.0, 2.2, 5.4), (0, .7, 0), 46, 0), (80.2, (-1.3, 6.6, 5.6), (0, 0, .1), 48, 0)], "harita", (0, 0, 0), 9, (.95, .80, .55, .06), base=MAP, lamp=(0, 2.4, 1.2, .3), ink=2., sd=.2)
def _(m, t):
    k = ease(78.3, 79.75, t)
    bars(m, lambda i, d: 1 - sat(k * 1.5 - .5 * sat(1 - d / 5)), 1., sink=True)
    pump(m, MAP, -.1, None, .74)
    m.uniforms["pulse"] = (0, MAP[2], 3.1, .9 * (1 - k))
    m.uniforms["mist"] = (*lerp(V(.45, .12, .13), V(.62, .42, .28), k), .78)


@shot("sen", 80.12, [(80.06, (-.3, 2.5, 4.2), (0, 2.75, 0), 47, 0), (81.5, (-.1, 2.55, 3.5), (0, 2.85, 0), 47, 0)], "gun", (0, 0, 0), 10, (.9, .84, .7, .10))
def _(m, t):
    k = ease(80.85, 81.05, t)
    act(m, t, snow, V(0, 0, 0), .02, "talk" if t < 80.85 else "smug", [(-.36, 1.45, .42), (.36, 1.5, .42)] if t < 80.2 else [(-lerp(.42, .80, k), lerp(1.5, 1.95, k), .55), (lerp(.42, .80, k), lerp(1.5, 1.95, k), .55)], nod=.04 * sin(t * 8), bank=.04)
    for i, (w, x, z) in enumerate(((fat, -2.3, -4.2), (baker, 2.3, -3.6), (thin, 1.0, -6.2), (flat, -1.0, -6.6))):
        act(m, t, w, V(x, 0, z), .1 * i, "surprised", [None, (.27, 2.98, .62)], nod=-.5, lean=-.12, gaze=(0, 1))


@shot("gok", 81.46, [(81.4, (.6, 8.6, 4.6), (0, 2.6, -.6), 50, 6), (83.85, (-.3, 6.9, 4.0), (0, 2.4, -.7), 50, -4)], "gun", (0, 0, -1), 12, (.9, .84, .7, .06))
def _(m, t):
    row = ((baker, -1.6, 0.4), (gent, -.15, .1), (flat, 1.35, .5), (fat, -2.2, -1.6), (thin, -.75, -1.9), (wash, .8, -1.75), (sci2, 2.3, -1.4), (kid, .5, 1.5), (sci1, -1.7, -3.5), (cen, .1, -3.6), (b1, 1.8, -3.3))
    for i, (w, x, z) in enumerate(row):
        k = ease(81.4 + .07 * i, 81.8 + .07 * i, t)
        h = ([None, (.28, 2.98, .62)] if i % 2 else [(-.95, 3.05 + .08 * sin(t * 5 + i), .55), None]) if i % 3 != 1 else [(-.35, 1.5, .4), (.30, 3.02, .60)]
        act(m, t, w, V(x, 0, z), .06 * sin(i * 3), ("surprised", "yuck", "shock")[i % 3] if i % 3 != 1 else "surprised", h, nod=-.62 * k, lean=-.16 * k, turn=.12 * sin(t * 1.6 + i * .3), gaze=(0, 1))


@shot("yer", 83.8, [(83.74, (.9, 2.9, 11.5), (.4, 2.4, -1), 50, 0), (84.45, (.3, 1.6, 12), (.0, 1.2, -1), 50, 0), (85.5, (-1.7, -3.3, 13.4), (-1.55, -3.3, 0), 50, 0), (86.3, (-.9, -4.2, 12.6), (-.95, -4.2, 0), 50, 0), (87.45, (.1, -4.7, 11.4), (-.35, -4.7, 0), 48, 2)], "kesit", (-1, -3, 0), 13, base=CUT, sd=.2)
def _(m, t):
    m.uniforms["filth"] = (ease(84.75, 86.15, t) * 1.02, ease(86.0, 87.3, t))
    pump(m, CUT + V(.9, .08, -.9), PYAW, .05 * sin(t * 2))
    for i, (w, x, z) in enumerate(((baker, -.55, -1.1), (gent, 2.45, -1.1), (flat, -1.9, -1.4), (thin, 3.7, -1.5), (fat, -3.4, -1.2))):
        act(m, t, w, CUT + V(x, .09, z), .1 * sin(i), "surprised", [None, (.27, 2.98, .62)] if i % 2 else [(-.80, 2.95, .5), None], nod=-.45, lean=-.14, gaze=(0, 1))
    f = ease(84.75, 86.15, t)
    r = np.random.default_rng(5).random((26, 3)); q = (r[:, 0] + t * .42) % 1
    x = -3.05 + 3.9 * q; ok = q < f
    y = -4.55 - 1.25 * q + .20 * np.sin(x * 3.1) + .09 * np.sin(x * 7.3 + 1) + (r[:, 1] - .5) * .4
    m.air.emit(CUT + np.stack((x, y, .06 + 0 * x), 1)[ok], .045 + .05 * r[ok, 2], .85, 4, r[ok, 1]) if ok.any() else None
    if f > .98:
        a = (np.arange(20) / 20 + t * .6) % 1
        m.air.emit(CUT + np.stack((.45 + .75 * a, -5.7 - 1.6 * a ** 1.5 + .1 * np.sin(np.arange(20)), .05 + 0 * a), 1), .10 + .22 * a, .55 * (1 - a), 4, a)


# the monument breaks into its own jittered blocks
NX, NY = 5, 6
def _shards():
    r = np.random.default_rng(12)
    gx, gy = np.meshgrid(np.linspace(0, 1, NX + 1), np.linspace(0, 1, NY + 1))
    jx = r.uniform(-.07, .07, gx.shape); jy = r.uniform(-.055, .055, gy.shape)
    jx[:, [0, -1]] = 0; jy[[0, -1]] = 0
    gx, gy = gx + jx, gy + jy
    out = []
    for j in range(NY):
        for i in range(NX):
            c = np.array([(gx[j, i], gy[j, i]), (gx[j, i + 1], gy[j, i + 1]), (gx[j + 1, i + 1], gy[j + 1, i + 1]), (gx[j + 1, i], gy[j + 1, i])])
            out.append((c, c.mean(0), r.normal(size=3), r.random(3)))
    return out
SHARDS = _shards()
TW, TH, TD = 4.0, 5.0, .75
def tablet(m, t):
    crack, fall = 88.9, 89.36
    for c, mid, ax, r in SHARDS:
        o = V((mid[0] - .5) * TW, 1.35 + mid[1] * TH, 0)
        s = fall + .30 * (mid[1]) * .5 + .12 * r[0] - .15 * abs(mid[0] - .5)
        a = max(0, t - s); gap = .985 - .018 * ease(crack, fall, t)
        vel = V((mid[0] - .5) * 3.2, 1.0 * r[1], 1.4 + 2.2 * r[2])
        g = 9.5; p = o + vel * a + V(0, -.5 * g * a * a, 0)
        floor = .30
        if p[1] < floor:
            th = (vel[1] + np.sqrt(vel[1] ** 2 + 2 * g * (o[1] - floor))) / g
            p = o + vel * min(a, th + .12) * V(1, 0, 1); p[1] = floor + .22 * r[0] * abs(sin(min(pi, (a - th) * 9)))
            a = th + .15 * (1 - np.exp(-(a - th) * 6))
        th = a * (2 + 3 * r[1]); u_ = unit(ax)
        K = np.array([[0, -u_[2], u_[1]], [u_[2], 0, -u_[0]], [-u_[1], u_[0], 0]])
        R = np.eye(3) + sin(th) * K + (1 - cos(th)) * K @ K
        q = np.c_[(c - mid) * [TW, TH] * gap, np.zeros(4)]
        fr = q + V(0, 0, TD / 2); bk = q - V(0, 0, TD / 2)
        w = TAB + p
        a2 = np.array([uv("tablet", *x) for x in c])
        uvs = np.c_[a2, np.zeros(4)]
        sq = lambda X: np.stack((X[[0, 1]], X[[3, 2]]))
        m.add(sq(fr) @ R.T + w, 95, 0, n=np.broadcast_to(R[:, 2], (2, 2, 3)), uv=sq(uvs), closed=False)
        m.add(sq(bk) @ R.T + w, 80, 7, n=np.broadcast_to(-R[:, 2], (2, 2, 3)), uv=sq(bk), closed=False)
        for i in range(4):
            j = (i + 1) % 4
            g2 = np.stack((np.stack((fr[i], fr[j])), np.stack((bk[i], bk[j]))))
            n = unit(np.cross(fr[j] - fr[i], V(0, 0, 1)))
            m.add(g2 @ R.T + w, 80, 7, n=np.broadcast_to(R @ n, (2, 2, 3)), uv=g2, closed=False)
    if t > fall:
        for j, x in enumerate((-1.5, 0, 1.5)):
            m.air.powder(TAB + V(x, 1.2, .8), (t - fall - .22 - .07 * j) / 1.5, 2.6)


@shot("tas", 87.4, [(87.34, (-2.6, 1.2, 9.6), (0, 3.5, 0), 52, -3), (88.8, (-.9, 1.4, 8.2), (0, 3.75, 0), 52, 0), (90.25, (-.4, 1.8, 9.2), (0, 3.0, 0), 54, 2)], "kizil2", (0, 2, 0), 12, (*CR, .30), base=TAB, sd=.18)
def _(m, t):
    tablet(m, t)
    k = ease(88.95, 89.3, t)
    for i, (w, x, z, y) in enumerate(((prof, -3.0, 2.2, 2.1), (sci1, 3.0, 2.4, -2.1), (gent, 2.0, 3.6, -2.6))):
        act(m, t, w, TAB + V(x, 0, z), y, "blink" if t < 88.9 else "shock", [(-.2 - .35 * k, 1.8 + .9 * k, .5), (.2 + .35 * k, 1.8 + .9 * k, .5)], nod=(.22 - .4 * k), lean=.12 - .3 * k)


# ---- finale: loose strokes that only make sense from one point in space
FEYE, FAIM, FFOV = V(0, 11.4, 3.3), V(0, 0, -.15), 48.
def _strokes():
    r = np.random.default_rng(18)
    e, basis, lens, vp, f = project(np.r_[FEYE, unit(FAIM - FEYE), np.linalg.norm(FAIM - FEYE), FFOV, 0])
    shp = []                                               # (x, y, w, tone) in picture units, pump drawing
    def fill(x0, x1, y0, y1, c=16, x0b=None, x1b=None):
        n = max(1, round((y1 - y0) / .052))
        for i in range(n):
            u = (i + .5) / n; a = lerp(x0, x0b if x0b is not None else x0, u); b = lerp(x1, x1b if x1b is not None else x1, u)
            k = max(1, round((b - a) / .17))
            for j in range(k):
                shp.append((a + (b - a) * (j + .5) / k, y0 + (y1 - y0) * u, (b - a) / k * .93, 0., c))
    fill(-.34, .34, -.86, -.76); fill(-.23, .23, -.76, -.62); fill(-.17, .17, -.62, .28)
    fill(-.23, .23, .28, .36); fill(-.18, .18, .36, .52, 16, -.05, .05); fill(-.04, .04, .52, .62)
    for i in range(5):
        shp.append((-.23 - .035 * i, -.02 - .012 * i * i, .10, .35, 16))
    for i in range(3):
        shp.append((-.40, -.14 - .055 * i, .10, 0., 16))
    P_ = smooth_path([(.17, .20, 0), (.30, .29, 0), (.47, .22, 0), (.55, .02, 0), (.565, -.26, 0), (.60, -.40, 0)], 15)
    for a, b in zip(P_[:-1], P_[1:]):
        d = b - a; shp.append((*((a + b) / 2)[:2], np.linalg.norm(d) * 1.25, float(np.arctan2(d[1], d[0])), 4))
    out = []
    for x, y, w, a, c in shp:
        ray_ = basis @ V((x * .93) * .5625 * lens * 1.0, (y * .60 + .20) * lens * 1.0 * .92, -1.)
        z = r.uniform(4.4, 11.0) if True else 0
        q = FEYE + ray_ * z
        if q[1] < .25:
            z *= (FEYE[1] - .25) / (FEYE[1] - q[1]); q = FEYE + ray_ * z
        s = z * lens
        out.append((q, basis @ roll(a), V(w * .93 * .5625 * s, .060 * s * (.55 if c == 16 else .8) * .62, .022 * s), c, r.random(4)))
    return out
STROKES = _strokes()


@shot("son", 90.2, [(90.14, (7.4, 1.6, 6.6), (0, 2.6, 0), 52, 9), (91.0, (6.2, 3.6, 6.2), (0, 2.4, 0), 52, 6), (91.95, (1.9, 9.6, 4.2), (0, .8, -.1), 50, 1), (92.35, tuple(FEYE), tuple(FAIM), FFOV, 0), (94.7, tuple(FEYE), tuple(FAIM), FFOV, 0)], "harita", (0, 0, 0), 9, (.95, .78, .5, .05), base=MAP, lamp=(3, 5, 2, .25), ink=1.8, sd=.13)
def _(m, t):
    k = ease(92.1, 92.5, t)
    m.uniforms["mist"] = (.90, .62, .34, .82 * (1 - ease(91.3, 92.0, t)) + .03)
    for q, R, s, c, r in STROKES:
        w = (1 - k) * .10
        B(m, MAP + q + w * V(sin(t * 2 + r[0] * 9), sin(t * 2.4 + r[1] * 9), sin(t * 1.8 + r[2] * 9)), s * (1 + .12 * sin(pi * sat((t - 92.3 - .15 * r[3]) / .3))), 80, c, R)
    p = sat((t - 92.4) / .9)
    m.uniforms["pulse"] = (0, MAP[2], .4 + 7 * p, .8 * (1 - p) * (t > 92.4))
    m.air.emit(MAP + np.random.default_rng(1).random((50, 3)) * [10, 7, 10] + V(-5 + .2 * sin(t), .3, -5), .016, .5, 0, .4)
    if t > 92.9:                                           # Snow's hat enters below, tipped to the viewer
        pass


def animate(m, t):
    name = m.shot
    m.uniforms.update(pulse=(0., 0., 0., 0.), filth=(0., 0.), **LOOK[name])
    DRAW[name](m, t)


SHOTS.sort(key=lambda s: s.start)

scene = Scene(length=LENGTH, shots=SHOTS, world=world, animate=animate, cast=tuple(w.spec for w in (snow,)), cues=[], music=0,
              shader=(P / "london.glsl").read_text(), art=atlas(), caption_words=2)
