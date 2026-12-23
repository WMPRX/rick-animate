"""El Arabası: the answer is on screen from the first frame. Shots follow words.json, so a new recording retimes the film."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
from kit import *
from sets import MARKET, PIT, ROOM, VOID, WEST, SOLD, art, card, counter, world
from engine.animation import glance
from engine.camera import Shot, project
from engine.scene import Scene
from engine.transitions import Transition

WORDS = json.loads((HERE / "words.json").read_text(encoding="utf-8"))


def key(i, end=False):
    return WORDS[i]["e" if end else "s"]


def find(text, n=0):
    """Start of the nth word that begins with text."""
    hits = [w["s"] for w in WORDS if w["w"].strip('"“”').lower().replace("i̇", "i").startswith(text)]
    return hits[n]


CUT, KEYS, ACT, KW = {}, {}, {}, {}
ORDER = []


def shot(name, start, keys, **k):
    """keys: (seconds after the cut, eye, aim, fov[, bank]). A stage offset moves both points."""
    def add(f):
        ORDER.append(name); CUT[name] = start; KEYS[name] = keys; ACT[name] = f; KW[name] = k
        return f
    return add


def when(m, t, a, b=None, w=.25):
    return ease(a, a + w, t) if b is None else ease(a, a + w, t) * (1 - ease(b, b + w, t))


MORN = dict(mist=(1., .80, .58, .20), grade=(1.05, 1., .93, .25))
DAY = dict(mist=(.78, .90, 1., .14), grade=(1.03, 1.01, .95, .2))
SUN = dict(mist=(1., .58, .34, .34), grade=(1.10, .94, .84, .4))
WARM = dict(grade=(1.05, .97, .90, .3))
DARK = dict(mist=(.10, .05, .18, .35), grade=(.92, .86, 1.12, .45))


def arm(m, u, z=-3.0):
    """Barrier arm, u=0 closed, 1 open."""
    p = V(-.95, 1.22, z)
    B(m, V(-.95, .62, z), (.34, 1.24, .42), 80, TONES["steel"])
    R = tilt(-1.32 * u)
    B(m, p + R @ V(0, 0, 2.75), (.15, .20, 6.0), STRIPE, 0, R)
    B(m, p + R @ V(0, 0, -.55), (.34, .5, .6), 80, TONES["iron"], R)


def days(m, v):
    c = V(5.78, 3.85, -3.95)
    counter(m, c, art, v, places=4, s=.90)
    B(m, c + V(0, 1.02, 0), (1.55, .74, .16), 80, TONES["red"])
    card(m, c + V(0, 1.02, .09), 1.45, .64, art.uv, "gun")


def heap(m, size):
    dune(m, V(10.6, -.1, -14.5), 2.6 + 5.6 * size, .8 + 5.0 * size, SAND, 2.)


def birds(m, t, c=V(6, 13, -30)):
    for i in range(5):
        p = c + V(3.2 * i - 5 + t * 1.3, 1.3 * sin(i * 2.1), i * 2.)
        f = .5 * sin(t * 9 + i * 2)
        for d in (-1, 1):
            tube(m, bez(p, p + V(d * .35, .28 + .2 * f, 0), p + V(d * .85, f, 0), 5), np.array([.06, .06, .05, .04, .01]), 80, TONES["iron"], n=5)


def motes(m, t, c, span=(7, 4, 7), n=60, tone=9):
    g = np.random.default_rng(8).random((5, n))
    q = np.asarray(c) + np.stack([((g[i] * span[i] + t * v) % span[i]) - span[i] / 2 for i, v in enumerate((.22, .08, .05))], 1)
    m.air.emit(q, .008 + .014 * g[3], .75, 8, .7 + .3 * g[4])


def drift(m, t, season, c=V(1.5, 3.5, 0)):
    g = np.random.default_rng(12).random((6, 220))
    sp = V(15, 9, 13)
    if season == 3:
        v = V(-.7, -1.5, .2); r, k, a = .020 + .035 * g[3] ** 2, 0, .95
    elif season == 2:
        v = V(-1.5, -.9, .3); r, k, a = .045 + .04 * g[3], 10, 1.
    elif season == 0:
        v = V(-.8, -.5, .2); r, k, a = .028 + .022 * g[3], 10, 1.
    else:
        return
    q = (g[:3].T * sp + v * t + np.stack((.3 * np.sin(t * 2 + 9 * g[4]), 0 * g[0], .3 * np.cos(t * 1.7 + 9 * g[5])), 1)) % sp - sp / 2
    w = g[4] if season == 3 else .86 + .12 * g[4] if season == 2 else .02 + .03 * g[4]
    n = 220 if season == 3 else 70
    m.air.emit((np.asarray(c) + q)[:n], r[:n], a, k, w[:n])


# ================================================================== 1. the hook
V0 = .60 * 1.9                                          # his walking speed

T1 = find("sadece") - .05


@shot("teker", 0, [(0, (.42, .50, 2.35), (-2.75, 1.42, -.1), 62, -5), (1.2, (1.9, .60, 2.4), (-1.15, 1.35, .0), 61, -3),
                   (2.6, (3.5, 1.9, 2.8), (-.6, 2.05, .0), 53, 2), (4.3, (5.3, 2.35, 2.7), (1.1, 2.3, 0), 50, 2)], light="morning", shadow=((0, 0, 0), 14), sd=.2, caption=.80)
def teker(m, t, u):
    look(m, 0, **MORN)
    p, q, _ = pusher(m, t, x0=-4.6, tone="red", gaze=(0, 0) if u < 2.4 else (.2, 0))
    m.air.emit(q(0, .05, -.2) + np.random.default_rng(1).normal(size=(12, 3)) * .12 + V(-.2, .1, 0), .10, .16, 9, .5)
    pour(m, q(.60, 1.14, -.75), t, 1.0, 26, .05, .8, 1.1, size=.016)
    heap(m, .02); motes(m, t, p + V(3, 2, 1))


@shot("kapi", T1 - .95, [(0, (-1.4, 2.7, 10.2), (1.5, 2.75, -1.2), 50, 0), (2.6, (-.2, 2.4, 9.0), (2.2, 2.5, -1.2), 49, 0)], light="morning", shadow=((3, 0, -2), 15), caption=.80)
def kapi(m, t, u):
    look(m, 0, **MORN)
    pusher(m, t, x0=-1.2, t0=CUT["kapi"], tone="red")
    arm(m, ease(-.3, .8, u)); days(m, 1); heap(m, .03)
    person(m, t, sef, V(1.5, 0, -2.6), .1 + .35 * ease(0, 2, u) * 0, "squint" if u < .2 else "determined", [(-.35, 1.75, .42), (.35, 1.75, .45)], turn=lerp(-.55, .25, ease(.1, 2., u)), gaze=(-.3, -.2), head_bank=.04)
    person(m, t, genc, V(2.95, 0, -2.9), .05, "neutral", None, turn=lerp(-.6, .1, ease(.3, 2.2, u)), gaze=(-.6, -.2))
    birds(m, t); motes(m, t, V(1, 2, 2))


@shot("kum", find("değersiz") - .05, [(0, (.3, 4.3, 1.6), (-.05, 1.0, 0.), 52, 9), (1.7, (.15, 3.5, 1.25), (-.05, 1.05, 0.), 50, 4)], light="morning", shadow=((0, 0, 0), 9), rig="push", caption=.80)
def kum(m, t, u):
    look(m, 0, **MORN)
    p, q, _ = pusher(m, t, x0=8., t0=CUT["kum"], tone="red", heap=.42)
    m.rig = p
    pour(m, q(.60, 1.14, -.75), t, 1.0, 26, .05, .8, 1.1, size=.016)


# ================================================================== 2. suspicion
T2 = find("gümrük")


@shot("suphe", T2 - .12, [(0, (.2, 2.75, 5.2), (.05, 2.55, 0), 46, -3), (2.4, (.15, 2.75, 4.2), (.05, 2.6, 0), 46, -1)], light="morning", shadow=((0, 0, -1), 9), at=(2.6, 0, -2.6), caption=.82)
def suphe(m, t, u):
    look(m, 0, **MORN)
    o = V(2.6, 0, -2.6); days(m, 1); heap(m, .03)
    for i, (w, x, z, y) in enumerate(((genc, -.92, -.35, .12), (topar, 1.05, -.2, -.12), (sef, .05, .25, 0))):
        d = .15 * i + .1
        k = when(m, u, d, w=.3)
        person(m, t, w, o + V(x, 0, z), y, "squint" if False else ("determined" if k > .5 else "neutral"), [(-.36, 1.55, .46), (.36, 1.5, .5)] if w is sef else None,
               lean=.10 * k, nod=.05 * k, turn=lerp(-.35, .30, ease(.5, 2.2, u)) * (1 - .3 * i), gaze=(lerp(-.8, .8, ease(.5, 2.2, u)), -.1), head_bank=(-.12, .12, 0)[i] * k)


@shot("mercek", find("bir", 1) - .05, [(0, (-.5, 2.75, 3.3), (.02, 2.85, .3), 44, 3), (2.8, (-.35, 2.75, 2.55), (.05, 2.86, .3), 42, 5)], light="morning", shadow=((0, 0, 0), 8), at=(2.6, 0, -2.6), caption=.84)
def mercek(m, t, u):
    look(m, 0, **MORN)
    o = V(2.6, 0, -2.6); days(m, 1); heap(m, .03)
    m.uniforms["lamp"] = tuple(o + V(.4, 3.6, 3.2)) + (1.5,)
    k = ease(.15, .55, u)
    c = o + V(lerp(.75, .17, k), lerp(2.0, 2.84, k), lerp(.9, 1.13, k))
    g = magnifier(m, c, rot(-.12), .80, eye=(.09 * glance(u + .2, 2, .7), -.02) if k > .9 else None)
    h = rot(0).T @ (g - o)
    person(m, t, sef, o, 0, "determined", [(-.45, 1.7, .4), tuple(h)], nod=.03, head_bank=-.08 * k)
    person(m, t, topar, o + V(1.35, 0, -1.4), -.2, "determined", None, turn=-.1, gaze=(-.5, 0))
    motes(m, t, o + V(0, 2.5, 2), (4, 3, 3), 30)


# ================================================================== 3. three failed searches
T3 = find("ilk")


@shot("elek", T3 - .12, [(0, (-3.9, 2.9, 7.4), (.15, 1.75, 0), 50, 2), (2.7, (-2.6, 2.6, 6.5), (.1, 1.7, 0), 48, 0)], light="morning", shadow=((1, 0, 0), 11), at=(3.0, 0, .3), caption=.80)
def elek(m, t, u):
    look(m, 0, **DAY)
    o = V(3.0, 0, .3); days(m, 1); heap(m, .03); arm(m, 0)
    sh = .16 * sin(u * 15)
    c = o + V(sh, 2.0 + .03 * sin(u * 30), 0)
    sieve(m, c, roll(.10 * sin(u * 15 + 1)), .66, .75 - .22 * u)
    pour(m, c - V(0, .1, 0), t, 1.75, 330, .52, .15, 1.6, size=.020)
    mound(m, o + V(0, 0, 0), 1.0 + .12 * u, .30 + .20 * u)
    m.air.emit(o + np.random.default_rng(3).normal(size=(16, 3)) * V(.6, .12, .5) + V(0, .35, 0), .34, .17, 9, .5)
    for w, x, y, d in ((genc, -1.35, pi / 2 - .25, 1), (topar, 1.4, -pi / 2 + .25, -1)):
        p = o + V(x, 0, .05); A = rot(y).T
        person(m, t, w, p, y, "determined" if d > 0 else "neutral", [tuple(A @ (c + V(-d * .60, 0, .32 * d) - p)), tuple(A @ (c + V(-d * .60, 0, -.32 * d) - p))], bank=0, lean=.10 + .06 * sh * d, nod=.22, gaze=(0, -.8), bob=.02 * abs(sin(u * 15)))
    barrow(m, o + V(2.7, 0, -2.5), pi / 2 + .2, "red", .25)
    person(m, t, dede, o + V(.02, 0, -2.5), -.1, "smile", [(-.16, 1.35, .42), (.16, 1.35, .42)], turn=.1, gaze=(.3, 0))


@shot("elek2", find("tek") - .06, [(0, (.35, 2.35, 3.5), (0, 2.62, 0), 46, 4), (2.9, (.2, 2.5, 2.7), (0, 2.78, 0), 43, 1)], light="morning", shadow=((0, 0, 0), 8), at=(3.0, 0, .3), caption=.84)
def elek2(m, t, u):
    look(m, 0, **DAY)
    o = V(3.0, 0, .3); days(m, 1); heap(m, .03)
    k = ease(.1, .5, u); d = ease(find("bile") - T3e, find("bile") - T3e + .5, u)
    c = o + V(.02, lerp(1.9, 2.62, k) - .55 * d, lerp(.55, .80, k))
    sieve(m, c, tilt(lerp(.2, 1.25, k) - .45 * d) @ roll(.05 * sin(u * 3)), .60)
    pour(m, c + V(.2, -.5, 0), t, 1.4, 22, .05, .4, 1.2, size=.014)
    person(m, t, sef, o, 0, "sad" if d > .5 else "surprised", [tuple(c - o + V(-.60, -.02, -.05)), tuple(c - o + V(.60, -.02, -.05))], nod=.14 * d, head_bank=.06 * sin(u * 2) * (1 - d) + .10 * d, gaze=(0, -.3 * d) if d < .5 else (0, -.7))
    person(m, t, dede, o + V(-1.75, 0, -1.9), .35, "smile", None, turn=.1)


T3e = find("tek") - .06
T4 = find("ertesi")


@shot("dedektor", T4 - .10, [(0, (5.8, 4.5, .9), (5.78, 4.15, -4), 58, 0), (.75, (5.6, 4.4, 1.2), (5.7, 4.05, -4), 58, 0), (1.55, (1.6, 2.7, 6.7), (3.35, 1.85, -.2), 50, -2), (3.0, (2.1, 2.5, 6.0), (3.4, 1.75, -.1), 49, 0)], light="noon", shadow=((3, 0, -1), 11), sd=.17, caption=.80)
def dedektor(m, t, u):
    look(m, 0, **DAY)
    a, b = .10, .42
    days(m, 1 + 6 * 0 + (0 if u < a else 6.999 * ease(a, b, u))); heap(m, .08); arm(m, 0)
    p = V(3.9, 0, .1)
    q, _ = barrow(m, p, pi / 2 - .15, "sky", .9, 0.)
    s = q(0, 1.18, -.92)
    sack(m, s, rot(.3) @ roll(.05), .92)
    sw = sin((u - .8) * 4.6)
    head = s + V(.48 * sw, 1.32 + .05 * sin(u * 9), .30)
    o = V(4.9, 0, -1.45); y = -.62; A = rot(y).T
    g = o + rot(y) @ V(.05, 1.72, .52)
    beep = (u * 5.5) % 1 < .5
    detector(m, g, head, t, beep)
    person(m, t, genc, o, y, "determined", [tuple(A @ (g - unit(head - g) * .28 - o)), tuple(A @ (g + unit(head - g) * .10 - o))], turn=.2 * sw - .15, nod=.16, lean=.10, gaze=(-.2, -.7))
    person(m, t, sef, V(3.15, 0, -2.0), .1, "determined", [(-.36, 1.55, .45), (.36, 1.5, .48)], turn=.2, nod=.1, gaze=(.3, -.6))
    person(m, t, dede, V(1.35, 0, .05), .75, "smile", [(-.2, 1.35, .40), (.2, 1.35, .40)], gaze=(.4, 0))
    if beep:
        star(m, g - unit(head - g) * .36 + V(0, .26, .1), eye3, .22, "alarm")


T4b = find("çuvalı")
RIP = find("parçaladılar") + .12


@shot("cuval", T4b - .08, [(0, (-.6, 2.2, 4.6), (.05, 1.65, 0), 50, 5), (.4, (-.4, 2.1, 3.9), (.05, 1.7, 0), 50, 3), (1.6, (-.2, 2.3, 5.4), (0, 1.9, 0), 54, -2)], light="noon", shadow=((0, 0, 0), 9), at=(3.4, 0, .3), caption=.82, sd=.11)
def cuval(m, t, u):
    look(m, 0, **DAY)
    o = V(3.4, 0, .3); heap(m, .08); days(m, 8)
    age = t - RIP
    k = ease(-.10, .06, age)
    c = o + V(0, 1.15, .35)
    if age < .04:
        sack(m, c + V(0, 0, 0) + V(.02, .01, 0) * sin(u * 60), roll(.05 * sin(u * 40)), 1.0 + .06 * ease(-.35, 0, age))
    else:
        for d in (-1, 1):                               # two halves in his hands
            sack(m, o + V(d * lerp(.3, 1.02, ease(0, .2, age)), 2.0 + .55 * ease(0, .2, age), .40), roll(-d * (.5 + .8 * ease(0, .3, age))), .62, 0.)
        blast(m, c + V(0, .55, .0), age, 620, 5.4, .034, floor=0.)
    hx = lerp(.44, 1.05, k)
    person(m, t, topar, o, 0, "determined" if age < 0 else "shock", [(-hx, 1.95 + .65 * k, .42), (hx, 1.95 + .65 * k, .42)], lean=.12 * (1 - k) - .10 * k, bob=-.08 * (1 - k), gaze=(0, -.6) if age < 0 else None)
    person(m, t, genc, o + V(-1.55, 0, -1.0), .35, "neutral" if age < .1 else "shock", [(-.55, 2.6 * k + 1.3 * (1 - k), .35), (.55, 2.55 * k + 1.3 * (1 - k), .35)], lean=-.12 * k)
    person(m, t, sef, o + V(1.65, 0, -1.1), -.35, "neutral" if age < .15 else "shock", None, lean=-.12 * k)


@shot("bombos", find("yine") - .05, [(0, (.1, 2.35, 6.3), (.0, 2.05, 0), 50, 0), (1.9, (.05, 2.45, 5.0), (.0, 2.2, 0), 49, 0)], light="noon", shadow=((0, 0, 0), 9), at=(3.4, 0, .3), caption=.82)
def bombos(m, t, u):
    look(m, 0, **DAY)
    o = V(3.4, 0, .3); heap(m, .08); days(m, 8)
    pile = (.55, .62, .5)
    for i, (w, x, z, y) in enumerate(((genc, -1.12, -.15, .1), (sef, .0, .1, 0), (topar, 1.18, -.1, -.1))):
        p = o + V(x, 0, z)
        mound(m, p, 1.05, pile[i] + .25, seed=i * 2.)
        f = o + V(0, 2.02 + .06 * sin(u * 7), .75)
        h = [(-.30, 2.05 + .02 * sin(u * 9), .62), (.30, 2.05, .62)] if w is sef else None
        at, hd, H = person(m, t, w, p, y, ("blink", "sad", "sick")[i] if (u % 1.1) > .12 else "blink", h, turn=(.25, 0, -.25)[i] * ease(.4, .8, u), head_bank=(.1, 0, -.12)[i], nod=.12 if w is sef else .05, gaze=(0, -.7) if w is sef else None)
        mound(m, hd + H @ V(0, .62, 0), .62, .44, H, i + 3.)
        for d in (-1, 1):
            mound(m, m.shoulder[d] + V(0, .04, 0), .22, .13, eye3, i + d)
        pour(m, hd + H @ V(.42, .55, .2), t + i, 2.2, 20, .05, .5, .8, size=.015, seed=i)
        if w is sef:
            sack(m, o + V(0, 2.12, .80), tilt(pi) @ rot(.2 * sin(u * 5)), 1.0, .12)
            pour(m, o + V(0, 1.1, .8), t, 1., 12, .04, .4, .9, size=.014)
    pusher(m, t, x0=-4.6 + 0., t0=CUT["bombos"], z=-2.4, origin=o + V(-3.2, 0, -2.3), tone="sky", sand=.55, gaze=(0, 0))
    m.air.emit(o + np.random.default_rng(6).normal(size=(24, 3)) * V(1.6, .5, .6) + V(0, .8 + .3 * u, .4), .55, .14 * (1 - u / 2.4), 9, .5)


# ================================================================== 4. ridicule
T5 = find("memurlar", 1)


def reach(k, *target):
    """Hands on their way from hanging (k=0) to a gesture (k=1), so no pose ever snaps."""
    return [None if q is None else tuple(lerp(np.array([d * .56, 1.22, .10]), np.asarray(q, float), k)) for d, q in zip((-1, 1), target)]


def crowd(m, t, o, h=1., moods=("squint",) * 3, look_=0.):
    """Three officers doubled up with laughter."""
    for i, (w, x, z, y) in enumerate(((genc, -1.15, -.25, .30), (sef, .05, -.05, 0), (topar, 1.22, -.2, -.3))):
        f = abs(sin(t * (8.2 + i * .7) + i)) * h
        hands = [[(-.30, 1.55, .40), (.95, 2.05 + .1 * f, .75)], [(-.24, 1.45, .46), (.24, 1.45, .46)], [(-.75, 1.75 + .15 * f, .5), (.25, 1.30, .60)]][i]
        person(m, t, w, o + V(x, 0, z), y, moods[i], reach(h, *hands), lean=(-.10 + .16 * sin(t * 2.1 + i * 2)) * h, bob=.05 * f, nod=-.12 * h * (.5 + .5 * sin(t * 2.1 + i * 2)), head_bank=.10 * sin(t * 4.1 + i * 2.) * h, turn=look_)


@shot("gulme", T5 - .10, [(0, (-1.6, 2.6, 7.6), (.2, 2.15, 0), 49, -2), (2.8, (-.6, 2.5, 6.3), (.1, 2.2, 0), 48, 1)], light="noon", shadow=((0, 0, 0), 11), at=(3.4, 0, -1.6), caption=.82)
def gulme(m, t, u):
    look(m, 1, **DAY)
    o = V(3.4, 0, -1.6); heap(m, .16); days(m, 42)
    crowd(m, t, o, ease(.25, .9, u), ("squint" if u > .5 else "smug", "squint" if u > .35 else "smug", "squint" if u > .7 else "smug"))
    pusher(m, t, t0=CUT["gulme"], origin=V(-1.0, 0, .9), tone="gold", gaze=(0, 0))


T5b = find("ihtiyar")


@shot("papatya", T5b - .10, [(0, (1.5, 2.7, 4.6), (.15, 2.05, 0), 48, 4), (1.0, (1.2, 2.4, 3.9), (.2, 2.05, 0), 47, 3), (2.5, (1.0, 2.3, 3.4), (.2, 2.05, 0), 47, 1)], light="noon", shadow=((0, 0, 0), 9), at=(3.2, 0, 0), caption=.84)
def papatya(m, t, u):
    look(m, 1, **DAY)
    o = V(3.2, 0, 0); heap(m, .16); days(m, 42)
    m.uniforms["lamp"] = tuple(o + V(.2, 3.2, 1.9)) + (1.1,)
    q, g = barrow(m, o + V(.9, 0, .3), pi / 2, "gold", 1., .0)
    s = q(.0, 1.52, -.92)
    k = ease(.55, 1.0, u)
    f = s + V(0, .75 * (1 - k) - .03, 0)
    daisy(m, f, t, .95)
    p = o + V(.55, 0, -1.15); y = -.30; A = rot(y).T
    hand = A @ (f + V(.05, .22 + .5 * ease(1.05, 1.35, u), -.02 - .3 * ease(1.05, 1.35, u)) - p)
    person(m, t, topar, p, y, "talk" if u < 2.25 else "squint", [(-.75, 1.55, .3) if u < 1.2 else (-.35, 1.35, .5), tuple(hand)], lean=.20 * k * (1 - .6 * ease(1.1, 1.5, u)), nod=.10, turn=-.35, gaze=(-.6, -.1), bob=.03 * abs(sin(t * 8)))
    person(m, t, genc, o + V(1.9, 0, -1.75), -.4, "squint", [(-.24, 1.6, .42), (.24, 1.6, .42)], bob=.05 * abs(sin(t * 9)), head_bank=.1 * sin(t * 4))
    pd = q(0, 0, -2.75); pd[1] = 0
    person(m, t, dede, pd, pi / 2 - .1, "smile", [tuple(rot(pi / 2 - .1).T @ (h - pd)) for h in g], turn=-.35, lean=.06, gaze=(.2, 0))


@shot("alay", find("diye") - .08, [(0, (4.6, 2.1, 1.9), (1.0, 2.0, -.3), 50, 2), (1.6, (6.1, 2.2, 2.1), (2.6, 2.05, -.3), 49, 0)], light="noon", shadow=((3, 0, 0), 11), caption=.80)
def alay(m, t, u):
    look(m, 1, **DAY)
    p, q, r = pusher(m, t, x0=.2, t0=CUT["alay"], z=.4, tone="gold", extra=lambda m, t, q: daisy(m, q(0, 1.50, -.92), t, .95), turn=.12, gaze=(.3, .1))
    m.uniforms['lamp'] = tuple(p + V(1.6, 3.4, 1.8)) + (1.0,)
    crowd(m, t, V(-.6, 0, -2.3), 1., look_=.35)
    arm(m, 1)


# ================================================================== 5. months chase years: one frame, four seasons
T6 = find("aylar")
YEAR = [("bahar", T6 - .12, 0, "pink", 200, 640, .30, sef), ("yaz", find("kovaladı") - .02, 1, "turquoise", 1100, 1500, .48, sef),
        ("guz", find("aynı") - .05, 2, "purple", 2000, 2400, .70, sef2), ("kis", find("sabah", 1) + .12, 3, "red", 3100, 3650, 1., sef3)]
M0, M1 = ((.1, 2.6, 9.8), (2.85, 2.75, -1.4), 48, 0), ((.5, 2.5, 9.0), (2.85, 2.65, -1.4), 47.5, 0)


def year(name, s0, season, tone, a, b, size, chief):
    i = [y[0] for y in YEAR].index(name)
    end = YEAR[i + 1][1] if i < 3 else find("geçiriyordu") + .95
    f0, f1 = (s0 - YEAR[0][1]) / (end_all() - YEAR[0][1]), (end - YEAR[0][1]) / (end_all() - YEAR[0][1])
    mix = lambda f: tuple(tuple(lerp(np.asarray(p, float), np.asarray(q, float), f)) if np.ndim(p) else lerp(p, q, f) for p, q in zip(M0, M1))
    sun = dict(bahar="morning", yaz="noon", guz="sunset", kis="morning")[name]
    tint = dict(bahar=dict(mist=(1., .86, .88, .16), grade=(1.04, 1., .98, .2)), yaz=dict(mist=(1., .90, .62, .18), grade=(1.07, 1.02, .88, .3)),
                guz=dict(mist=(1., .66, .42, .26), grade=(1.08, .95, .84, .35)), kis=dict(mist=(.80, .88, 1.05, .34), grade=(.95, 1., 1.10, .35)))[name]

    @shot(name, s0, [(0, *mix(f0)), (end - s0, *mix(f1))], light="morning" if name == "guz" else sun, shadow=((3, 0, -2), 15), caption=.80)
    def draw(m, t, u):
        look(m, season, **tint)
        L = end - s0
        pusher(m, t, x0=-.55, t0=s0 - .4, z=0., tone=tone, step=.60, cadence=1.9)
        c = a + (b - a) * ease(0, .8, u / L)
        days(m, c if u < L * .8 else b); heap(m, size); arm(m, 1)
        tired = i / 3
        person(m, t, chief, V(2.75, 0, -3.0), 0, ("squint", "smug", "neutral", "sad")[i], [(-.35, 1.6 - .1 * tired, .42), (.35, 1.6 - .1 * tired, .45)], turn=lerp(-.35, .2, ease(0, L, u)), gaze=(0, -.2), nod=.08 * tired, lean=.07 * tired)
        person(m, t, genc if i < 2 else topar, V(4.3, 0, -3.3), -.1, ("squint", "blink", "blink", "sick")[i], None, head_bank=.12 * (i > 0), nod=.10 * (i > 0))
        drift(m, t, season)
        if season == 3:
            for d, w in ((-1, 0), (1, 0)):
                pass


def end_all():
    return find("geçiriyordu") + .95


for y in YEAR:
    year(*y)

# ================================================================== 6. retirement
T7 = find("sonunda")


def cake(m, p, t):
    for r, y0, h, c in ((.62, 0, .34, "cream"), (.42, .34, .30, "pink")):
        soft(m, p + V(0, y0, 0), [.01, r, r * 1.02, r * .96, .01], [0, 0, h * .8, h, h], 80, TONES[c], n=41, rows=3)
        for j in range(12):
            a = j * pi / 6
            m.ball(p + V(r * .98 * cos(a), y0 + h * .86, r * .98 * sin(a)), .075, 80, TONES["white" if c == "pink" else "red"], n=11, m=8)
    for j in range(3):
        c = p + V((j - 1) * .17, .64, 0)
        tube(m, [c, c + V(0, .24, 0)], .028, 80, TONES[("sky", "gold", "mint")[j]], n=9)
        f = 1 + .2 * sin(t * 17 + j)
        shape(m, c + V(0, .25, 0), [.01, .03, .036, .02, .001], [0, .03 * f, .06 * f, .11 * f, .17 * f], 102, 0, roll(.12 * sin(t * 9 + j)), 9)


def confetti(m, t, c, age, n=260):
    if age < 0:
        return
    g = np.random.default_rng(31).random((6, n))
    v = np.stack(((g[0] - .5) * 6.5, 3.2 + 4 * g[1], (g[2] - .5) * 3.), 1)
    q = np.asarray(c) + v * (1 - np.exp(-1.7 * age)) / 1.7 - V(0, 1, 0) * (.95 * age * age / (1 + .55 * age))
    q[:, 0] += .16 * np.sin(age * 5 + 9 * g[3])
    m.air.emit(q, .040 * (.35 + .65 * np.abs(np.sin(age * 7 + 9 * g[4]))), 1., 10, g[5])


def party_hat(m, h, H, tone):
    soft(m, h + H @ V(0, .40, 0), [.34, .32, .02, .001], [0, .02, .72, .74], 80, TONES[tone], H @ tilt(-.1), n=33, rows=3)
    m.ball(h + H @ tilt(-.1) @ V(0, 1.14, .0) , .10, 80, TONES["white"], n=13, m=9)


@shot("emekli", T7 - .12, [(0, (1.5, 3.5, 7.6), (0, 3.0, -2.6), 52, -3), (3.6, (.5, 3.1, 5.3), (0, 2.75, -2.6), 50, 0)], light="parlor", shadow=(ROOM, 11), at=tuple(ROOM), caption=.80)
def emekli(m, t, u):
    look(m, 1, lamp=(*(ROOM + V(0, 5.6, -1)), 1.1), **WARM)
    o = ROOM
    cake(m, o + V(0, 1.26, -2.35), t)
    k = when(m, t, find("emeklilik") - .1, w=.3)
    person(m, t, sef3, o + V(0, 0, -3.75), 0, "neutral" if k < .5 else "sad", [(-.42, 1.55, .5), (.42, 1.55, .5)], nod=.10 * k, turn=.12 * glance(u, 2), gaze=(0, -.5))
    for w, x, tone, i in ((genc, -1.95, "turquoise", 0), (topar, 1.95, "orange", 1)):
        f = abs(sin(t * 6.4 + i))
        at, h, H = person(m, t, w, o + V(x, 0, -3.5), -.14 * np.sign(x), "squint", [(-.62, 1.9 + .75 * k + .1 * f, .45), (.62, 1.9 + .75 * k + .1 * f, .45)], hat=False, bob=.07 * f, head_bank=.08 * sin(t * 5 + i))
        party_hat(m, h, H, tone)
    confetti(m, t, o + V(0, 3.2, -2.6), t - find("emeklilik") - .05)


T8 = find("çantasını")


@shot("canta", T8 - .10, [(0, (1.3, 3.0, 3.6), (0, 2.05, -1.9), 47, 3), (2.2, (.5, 2.9, 2.7), (-.05, 2.35, -1.9), 45, 0)], light="parlor", shadow=(ROOM, 9), at=tuple(ROOM), caption=.84)
def canta(m, t, u):
    look(m, 1, lamp=(*(ROOM + V(1.5, 5.0, 0)), .9), **WARM)
    o = ROOM; p = o + V(0, 0, -3.6)
    stop = ease(find("toplamadan") - T8 + .1, find("toplamadan") - T8 + .6, u)
    s = o + V(.05, 1.26, -2.35)
    suitcase(m, s + V(.1, 0, 0), rot(pi / 2 + .25), 1.75 - .35 * stop)
    B(m, s + V(.08, .50, .28), (.55, .16, .5), 80, TONES["navy"], rot(.1)); B(m, s + V(.12, .49, -.28), (.5, .14, .42), 80, TONES["cream"], rot(-.15))
    m.ball(s + V(.12, .60, -.24), V(.16, .05, .16), 80, TONES["gold"], n=17, m=9)
    h = lerp(np.array([(-.50, 1.95 + .08 * sin(u * 7), .85), (.50, 1.95 - .08 * sin(u * 7), .85)]), np.array([(-.50, 1.98, .80), (.12, 2.42, .52)]), stop)
    person(m, t, sef3, p, 0, "neutral" if stop < .5 else "determined", [tuple(x) for x in h], turn=-.55 * stop, nod=.24 * (1 - stop), gaze=(0, -.8) if stop < .5 else (-.8, .1), head_bank=-.05 * stop)


T8b = find("yaşlı", 2)
G = V(6.6, 0, .2)                                       # where the confession happens


def rest_barrow(m, t, sand=1.):
    q, g = barrow(m, G + V(2.05, 0, .25), pi / 2 - .1, "red", sand, 0.)
    return q


@shot("yaklas", T8b - .08, [(0, (3.4, 2.6, 8.8), (5.5, 2.3, 0), 50, 0), (3.7, (4.5, 2.7, 6.0), (6.1, 2.55, 0), 47, 1)], light="sunset", shadow=((5, 0, 0), 12), caption=.82)
def yaklas(m, t, u):
    look(m, 1, lamp=(9.5, 4.7, -3.7, .8), **SUN)
    heap(m, 1.); days(m, 3650)
    rest_barrow(m, t)
    walk = find("fısıldadı") - .35 - CUT["yaklas"]
    st = .52; cad = 2.0; L = walk * st * cad
    k = ease(walk - .1, walk + .5, u)
    if u < walk:
        walker(m, t, sef3, G + V(-1.05 - L, 0, -.35), pi / 2, CUT["yaklas"], st, cad, "neutral", turn=-.15)
    else:
        person(m, t, sef3, G + V(-1.05, 0, -.35), pi / 2, "talk" if k > .9 else "neutral", reach(k, None, (-.02, 2.75, .70)), lean=.16 * k, turn=-.10, nod=.05, head_bank=0)
    person(m, t, dede, G, lerp(.35, -.05, k), "smile", [(-.16, 1.30, .42), (.16, 1.30, .42)], turn=-.35 * when(m, u, 1.1, w=.4) + .1 * k, gaze=(-.6 * k, 0))
    motes(m, t, G + V(-1, 2.4, 2), (6, 4, 4), 50)


T9 = find("bunca")


@shot("fisilti", T9 - .10, [(0, (5.6, 3.0, 4.7), (6.25, 2.72, 0), 45, 2), (3.2, (5.75, 2.95, 3.75), (6.25, 2.75, 0), 44, 0)], light="sunset", shadow=((6, 0, 0), 9), caption=.84)
def fisilti(m, t, u):
    look(m, 1, lamp=(9.5, 4.7, -3.7, .8), **SUN)
    heap(m, 1.); days(m, 3650); rest_barrow(m, t)
    e = find("kovamazlar") - CUT["fisilti"]
    lk = glance(u, 1, .85)
    person(m, t, sef3, G + V(-1.02, 0, .1), .75, "talk", [None, (.10, 2.55, .72)], lean=.10, turn=.35 * lk + .1, head_bank=-.05, gaze=(.8 * lk, 0), nod=.04)
    person(m, t, dede, G + V(.12, 0, .1), -.30, "smile" if u < e or u > e + .5 else "blink", [(-.16, 1.30, .42), (.16, 1.30, .42)], turn=-.25, gaze=(-.7, .2), bob=.015 * abs(sin(t * 5)) * (u > e), head_bank=.05)


T9b = find("yemin")


@shot("yemin", T9b - .12, [(0, (5.9, 2.35, 4.4), (5.55, 2.65, 0), 48, -4), (3.1, (5.8, 2.6, 3.2), (5.55, 2.85, 0), 45, -1)], light="sunset", shadow=((6, 0, 0), 9), caption=.84)
def yemin(m, t, u):
    look(m, 1, lamp=(9.5, 4.7, -3.7, .8), **SUN)
    heap(m, 1.); days(m, 3650)
    k = ease(.05, .4, u)
    no = when(m, t, find("kimseye") - .05, find("söylemeyeceğim") + .6)
    person(m, t, sef3, G + V(-1.05, 0, 0), .10, "talk", [(-lerp(.5, .80, k), lerp(1.3, 2.75, k), .42), (.10, 1.98, .46)], turn=.22 * sin(u * 9) * no, nod=-.03, gaze=(.3, .1))
    person(m, t, dede, G + V(.72, 0, -.9), -.5, "smile", None, turn=-.1)


T9c = find("bana")


@shot("gercek", T9c - .12, [(0, (8.6, 1.9, 5.2), (6.15, 1.85, 0), 48, 4), (2.6, (8.0, 2.0, 4.2), (6.15, 1.95, 0), 46, 2)], light="sunset", shadow=((6, 0, 0), 9), caption=.82)
def gercek(m, t, u):
    look(m, 1, lamp=(9.5, 4.7, -3.7, .8), **SUN)
    heap(m, 1.); days(m, 3650)
    d = ease(.0, .35, u)
    sh = .05 * sin(t * 10)
    person(m, t, sef3, G + V(-1.35, 0, .1), pi / 2 - .35, "panic", [(-.14, 1.75 - .5 * d + sh, .75), (.14, 1.75 - .5 * d + sh, .75)], bob=-.62 * d, lean=.12, nod=-.22, turn=.15, gaze=(.2, .7))
    person(m, t, dede, G + V(.15, 0, .0), -.75, "smile", [(-.16, 1.30, .42), (.16, 1.30, .42)], turn=.0, nod=.12, gaze=(-.4, -.4))


@shot("soru", find("sen") - .08, [(0, (5.85, 2.9, 3.5), (5.6, 2.93, 0), 44, 0), (2.8, (5.62, 2.92, 2.35), (5.55, 2.90, 0), 42, -6)], light="sunset", shadow=((6, 0, 0), 8), caption=.86)
def soru(m, t, u):
    look(m, 1, lamp=(9.5, 4.7, -3.7, .8), **SUN)
    heap(m, 1.); days(m, 3650)
    e = find("kaçırıyordun") - CUT["soru"]
    person(m, t, sef3, G + V(-1.05, 0, 0), .06, "talk" if u < e + .75 else "surprised", None, lean=.10 * ease(0, 2.2, u), nod=-.02, turn=.03 * sin(u * 3), gaze=(0, 0), head_bank=.05 * ease(e, e + .4, u))


T10 = find("yaşlı", 3)
WINK = find("kırptı") + .05


@shot("goz", T10 - .22, [(0, (6.8, 2.5, 4.0), (6.62, 2.42, 0), 44, 2), (1.6, (6.75, 2.55, 2.5), (6.62, 2.52, 0), 42, 0), (4.4, (6.68, 2.6, 1.95), (6.62, 2.56, 0), 41, -2)], light="sunset", shadow=((6, 0, 0), 8), caption=.86)
def goz(m, t, u):
    look(m, 1, lamp=(9.5, 4.7, -3.7, .8), **SUN)
    heap(m, 1.); rest_barrow(m, t)
    w = WINK <= t < WINK + .62
    talk = t > find("cevapladı") + .8
    k = ease(find("ve", 2) - .1, find("ve", 2) + .6, t) if False else ease(WINK + .7, WINK + 1.3, t)
    at, h, H = person(m, t, dede, G, .04, "wink" if w else "smile", [(-.16, 1.30, .42), (.16 + .1 * k, 1.30 + .85 * k, .42 + .1 * k)], turn=.06, lean=.08 * k, head_bank=-.12 * ease(WINK - .15, WINK + .1, t) * (1 - ease(WINK + .6, WINK + 1., t)), gaze=(0, 0))
    if w:
        a = (t - WINK) / .5
        twinkle(m, h + H @ V(.25, .02, .68), rot(.0), .14 * sin(pi * sat(a)), a * .8)
        twinkle(m, h + H @ V(.32, -.10, .66), rot(.0), .07 * sin(pi * sat(a * 1.2 - .2)), -a)


T11 = next(w["s"] for w in WORDS if w["w"].strip('"“”') == "El")


@shot("cevap", T11 - .06, [(0, (.6, 1.6, 7.6), (0, 1.0, 0), 46, -7), (.5, (.4, 1.6, 6.4), (0, 1.0, 0), 45, -3), (2.4, (.2, 1.6, 5.7), (0, .95, 0), 45, 0)], light="parlor", shadow=(VOID, 8), at=tuple(VOID), sd=.1, caption=.80)
def cevap(m, t, u):
    look(m, 1, shine=.10 + .10 * max(0, sin(u * 5)), lamp=(*(VOID + V(0, 5, 2)), 1.6), mist=(.35, .08, .10, .2), grade=(1.08, .98, .92, .3))
    y = .9 + .75 * u
    soft(m, VOID, [.01, 1.75, 1.8, 1.74, .01], [0, 0, .10, .16, .16], 80, TONES["gold"], n=65, rows=3)
    k = 1 + .10 * sin(min(u, .35) / .35 * pi) * (u < .35)
    q, g = barrow(m, VOID + V(0, .16, 0) + rot(y) @ V(0, 0, .95), y, "red", 0., 0., s=k)
    for j in range(16):                                 # turning rays behind it
        a = j * pi / 8 + u * .35
        c = VOID + V(0, 1.0, -5.5)
        d = V(cos(a), sin(a), 0); n = V(-sin(a), cos(a), 0)
        m.add(np.array([[c + d * .3 - n * .02, c + d * .3 + n * .02], [c + d * 11 - n * 1.05, c + d * 11 + n * 1.05]]), 80, TONES["gold" if j % 2 else "orange"], n=np.broadcast_to(V(0, 0, 1), (2, 2, 3)), closed=False)
    for i, (p, d) in enumerate(((V(.55, 1.22, -.3), .1), (V(-.55, 1.2, -1.5), .5), (V(.1, .75, .1), .9))):
        a = (u - d) % 1.1
        star(m, q(*p) + V(0, 0, .3), rot(.3), .30 * sin(pi * sat(a / .5)), "white", a)


T12 = next(w["s"] for w in WORDS if w["w"] == "Memur")
FREEZE = find("donakaldı") + .22


@shot("don", T12 - .14, [(0, (5.7, 2.9, 4.4), (5.55, 2.72, 0), 34, 0), (.55, (5.7, 2.9, 3.8), (5.55, 2.72, 0), 39, 0), (1.25, (5.62, 2.9, 1.9), (5.55, 2.82, 0), 66, 4), (2.4, (5.62, 2.9, 1.75), (5.55, 2.84, 0), 66, 5)], light="sunset", shadow=((6, 0, 0), 8), sd=.08, caption=.86)
def don(m, t, u):
    f = t >= FREEZE
    tf = min(t, FREEZE)
    look(m, 1, lamp=(9.5, 4.7, -3.7, .8 * (not f)), **(SUN if not f else dict(mist=(.45, .66, 1., .45), grade=(.62, .84, 1.28, .75))))
    heap(m, 1.)
    at, h, H = person(m, tf, sef3, G + V(-1.05, 0, 0), .05, "neutral" if u < .35 else "shock", reach(ease(.35, .55, u), (-.66, 1.35, .3), (.66, 1.35, .3)), hat=False, lean=-.06 * ease(.35, .5, u), idle=0. if f else 1.)
    from engine.characters import _material
    a = max(0., t - (T12 + .25)); j = 1.9 * a - 4.2 * a * a if a < .42 else 0
    _, slot = _material(m, sef3.spec, "neutral")
    kepi(m, h + V(0, max(0., j), 0) + H @ V(0, 0, 0), H @ roll(.5 * sin(min(1, a / .42) * pi)), slot, True)
    if f:
        g = np.random.default_rng(3)
        for i in range(9):                              # icicles on the peak and shoulders
            an = (-1.15, -1.0, -.86, -.72, 1.28, .72, .86, 1.0, 1.15)[i]
            p = h + H @ V(.72 * sin(an), .10, .52 + .22 * cos(an))
            l = (.10 + .13 * g.random()) * ease(0, .25, t - FREEZE)
            shape(m, p, [.001, .02, .035, .01], [-l, -l * .5, .0, .02], 80, TONES["sky"], n=9)
        g = np.random.default_rng(5).random((5, 60)); g[0] = np.where(abs(g[0] - .5) < .24, g[0] + np.sign(g[0] - .5) * .24, g[0])    # frost stays off his face
        m.air.emit(h + np.stack(((g[0] - .5) * 3.4, (g[1] - .5) * 3.2 - .25 * (t - FREEZE), .3 + g[2] * .9), 1), .012 + .02 * g[3], .9, 0, g[4])


# ================================================================== 7. the far side
T13 = next(w["s"] for w in WORDS if w["w"] == "Adam")
DUMP = min(find("kumu", 1) - .10, find("arabayı") - .22 - 1.15)    # the pour needs a second on screen


@shot("dok", T13 - .14, [(0, (3.0, 2.7, 9.2), (-.5, 2.4, -1.0), 52, 2), (1.7, (2.0, 2.6, 8.3), (-1.3, 2.2, -1.0), 50, 0), (3.2, (1.6, 2.3, 7.7), (-1.6, 1.9, -.9), 49, 0)], light="noon", shadow=(MARKET + V(-2, 0, -2), 14), at=tuple(MARKET), caption=.82)
def dok(m, t, u):
    look(m, 1, mist=(.70, .92, .92, .14), grade=(1.04, 1.02, .94, .25))
    o = MARKET; y = -pi / 2
    A = rot(y); stop = DUMP - .15 - CUT["dok"]; sp = .60 * 1.9
    end = o + V(.55, 0, -.6)
    if t < DUMP - .15:
        pusher(m, t, origin=end + V(sp * stop, 0, 0), t0=CUT["dok"], yaw=y, tone="red")
    else:
        k = ease(DUMP - .1, DUMP + .55, t)
        w = end + A[:, 2] * REACH
        q, g = barrow(m, w, y, "red", 1 - ease(DUMP + .15, DUMP + .75, t), 1., 1.02 * k)
        hands = [A.T @ (h - end) for h in g]
        person(m, t, dede, end + A[:, 2] * .55 * k, y, "smile", [tuple(h - V(0, 0, .55 * k)) for h in hands], lean=.13 + .06 * k, turn=.35, bob=0, gaze=(.3, 0))
        a = t - DUMP - .15
        if 0 < a < 1.5:
            pour(m, w + A[:, 2] * .35 + V(0, .95, 0), t, .9, 380, .42, .8, 2.2, A[:, 2] * .9, .026)
            m.air.emit(w + A[:, 2] * .9 + np.random.default_rng(4).normal(size=(26, 3)) * V(.5, .22, .5) + V(0, .5, 0), .55, .30 * (1 - a / 1.5), 9, .5)
        mound(m, w + A[:, 2] * .9 - V(0, .05, 0), 1.25, .75 * ease(.1, .9, a), seed=2., k=SAND)


@shot("sat", find("arabayı") - .22, [(0, (-.6, 2.7, 6.6), (1.25, 2.7, -1.2), 52, 3), (.42, (-.4, 3.0, 6.9), (1.2, 2.8, -1.4), 52, 1), (1.5, (.2, 10.6, 9.4), (.9, 1.2, -10.5), 57, -2)], light="noon", shadow=(MARKET + V(0, 0, -8), 21), at=tuple(MARKET), sd=.2, caption=.84)
def sat_(m, t, u):
    look(m, 1, mist=(.70, .92, .92, .14), grade=(1.04, 1.02, .94, .25))
    o = MARKET
    q, g = barrow(m, o + V(2.2, 0, .1), .75, "red", 0., 0., s=1.)
    p1, p2 = o + V(-.35, 0, -.9), o + V(2.35, 0, -2.2)
    c = o + V(.95, 1.75, -1.0)
    shake = V(0, .07 * sin(u * 13), 0) * (u < .9)
    person(m, t, dede, p1, 1.15, "smile", [None, tuple(rot(1.15).T @ (c + shake - p1))], gaze=(.3, .1), turn=-.2)
    person(m, t, hasan, p2, -.75, "squint", [tuple(rot(-.75).T @ (c + V(.12, .08, 0) + shake - p2)), (.4, 1.5, .5)], bob=.03 * abs(sin(u * 8)))
    for j in range(5):
        a = u - .12 * j
        if 0 < a < .8:
            x = c + V(-.5 * a, .55 + 2.0 * a - 3.4 * a * a, .3)
            m.shape(x, [.01, .13, .13, .01], [-.02, -.02, .02, .02], 80, TONES["gold"], rot(a * 9) @ tilt(1.4), n=17)
    person(m, t, ayse, o + V(4.6, 0, -1.2), -.9, "smile", None, gaze=(-.4, 0))
    person(m, t, veli, o + V(5.6, 0, .2), -1.2, "smile", None)


# ================================================================== 8. everyone looks at the sand
T14 = find("görüyorsunuz")


def ring(m, t, u, eye=(0, -.3), dim=False, lift=0.):
    """Three officers with lenses around the barrow."""
    o = VOID
    for i, (w, a, d) in enumerate(((genc, 2.45, 2.55), (sef, 3.28, 2.75), (topar, 4.05, 2.6))):
        c0 = o + V(-.31, 0, .0)
        p = c0 + V(d * sin(a) * .92, 0, d * cos(a)); y = a + pi
        A = rot(y)
        ln = p + A @ V(.10, w.L + 1.36 + .02 * sin(t * 2 + i), 1.0)
        tgt = o + V(-.31, 1.60, .05)
        z = unit(tgt - ln); x = unit(np.cross(up, z)); R = np.column_stack((x, np.cross(z, x), z))
        g = magnifier(m, ln, R @ tilt(0), .85)
        person(m, t, w, p, y, "determined", [None, tuple(A.T @ (g - p))], lean=.15, nod=.18, gaze=(0, -.7))
        if not dim:
            n = 8
            for j in range(n):                          # dashed line of sight, always onto the sand
                f = ((j + (t * 2.2) % 1) / n)
                if .06 < f < .95:
                    B(m, lerp(ln, tgt, f), (.062, .062, .17), 80, TONES["glow"], R)


@shot("dikkat", T14 - .14, [(0, (-2.0, 4.3, 7.4), (-.2, 2.1, -.9), 50, 3), (3.4, (1.2, 3.8, 6.5), (-.2, 2.05, -.9), 49, -1)], light="parlor", shadow=(VOID, 9), at=tuple(VOID), caption=.82)
def dikkat(m, t, u):
    look(m, 1, lamp=(*(VOID + V(0, 4.6, .8)), .9), **DARK)
    barrow(m, VOID + V(.0, 0, .9), .35, "red", 1., 0.)
    ring(m, t, u); motes(m, t, VOID + V(0, 2.6, 0), (6, 5, 5), 60)


@shot("kilit", find("koca") - .06, [(0, (1.1, 4.0, 4.9), (-.25, 2.0, -.5), 49, 5), (3.9, (.3, 3.6, 3.6), (-.3, 1.75, -.2), 46, -2)], light="parlor", shadow=(VOID, 7), at=tuple(VOID), caption=.86)
def kilit(m, t, u):
    k = when(m, t, find("değersiz", 1), w=.5)
    look(m, 1, lamp=(*(VOID + V(-.2, 3.4, .5)), .55 + .30 * k), **DARK)
    q, _ = barrow(m, VOID + V(.0, 0, .9), .35, "red", 1., 0.)
    ring(m, t, u)
    for j in range(6):
        a = (u * .9 + j * .37) % 1.2
        star(m, q(.35 * sin(j * 2.4), 1.42 + .1 * cos(j), -.9 + .5 * cos(j * 2.4)), rot(.15) @ tilt(-.5), .16 * k * sin(pi * sat(a / .6)), "glow", a)


T15 = find("kimse", 1)


@shot("neyin", T15 - .14, [(0, (.4, 2.9, 4.4), (0, 1.75, -.4), 46, -2), (1.2, (1.4, 1.9, 4.3), (0, 1.1, -.4), 46, 0), (2.6, (2.6, .9, 4.2), (0, 1.0, -.3), 47, 3), (4.1, (2.9, .85, 3.9), (0, 1.0, -.3), 47, 2)], light="parlor", shadow=(VOID, 7), at=tuple(VOID), sd=.25, caption=.84)
def neyin(m, t, u):
    k = when(m, t, find("neyin") - .1, w=.7)
    look(m, 1, shine=.55 * k * (.85 + .15 * sin(t * 5)), lamp=(*(VOID + V(1.0 * k, lerp(4.2, 1.3, k), lerp(.4, 1.9, k))), lerp(.8, .5, k)), **DARK)
    from engine.toon import xray
    q, _ = barrow(m, VOID + V(.0, 0, .9), .35, "red", 0., 0.)
    if k < .5:
        barrow(m, VOID + V(.0, 0, .9), .35, "red", 1., 0., body=False)
    else:
        with xray(m):
            barrow(m, VOID + V(.0, 0, .9), .35, "red", 1., 0., body=False)
    ring(m, t, u, dim=k > .5)
    if k > .5:
        for i, (p, d) in enumerate(((V(.60, 1.20, -.3), .0), (V(.58, 1.1, -1.4), .35), (V(.10, .78, .1), .7), (V(.42, 1.0, -2.3), .2))):
            a = (t - T15 - d) % 1.0
            star(m, q(*p) + V(.1, 0, .12), rot(.65), .24 * sin(pi * sat(a / .55)), "white", a)


# ================================================================== 9. not the deepest place
T16 = find("oysa")


@shot("cukur", T16 - .16, [(0, (.3, 1.7, 8.6), (.15, 1.75, -2.6), 50, 0), (1.3, (.3, .6, 9.6), (.15, .4, -2.4), 52, 0), (2.9, (.1, -4.6, 9.0), (0, -5.9, -2.2), 50, 2), (4.4, (0, -4.2, 13.2), (0, -3.6, -2.2), 54, 0)], light="noon", shadow=(PIT + V(0, -2, 0), 13), at=tuple(PIT), sd=.22, caption=.84)
def cukur(m, t, u):
    look(m, 1, lamp=(*(PIT + V(-.9, -7.2, .3)), 1.5), **DAY)
    o = PIT; f = o + V(0, -9.9, -2.0)
    person(m, t, sef, f + V(-.05, 0, -1.1), 0, "panic", [(-.5, 2.35, .4), (.55, 2.4 + .1 * sin(t * 9), .4)], gaze=(0, -.5))
    for w, x, y, ph in ((genc, -1.25, .95, 0), (topar, 1.15, -.95, 1.6)):
        p = f + V(x, 0, .25); A = rot(y)
        s = sin(t * 6 + ph)
        a, b = p + A @ V(.15, 1.95 + .15 * s, .35), p + A @ V(-.05, .45 + .30 * max(0, s), .95)
        spade(m, a, b)
        person(m, t, w, p, y, "determined", [tuple(A.T @ (lerp(a, b, .55) - p)), tuple(A.T @ (a - p))], lean=.22 - .1 * s, nod=.25, gaze=(0, -.7))
        g = np.random.default_rng(int(ph * 10)).random((5, 26)); v = (g[0] + t * .955 + ph) % 1
        m.air.emit(b + np.stack(((g[1] - .5) * 1.2 * v - np.sign(x) * .5 * v, 3.2 * v - 3.4 * v * v, .3 * g[2] * v), 1), .03 + .04 * g[3], 1., 8, .1 * g[4])
    lantern_(m, o + V(-1.55, -7.6, -.4), t)
    pusher(m, t, origin=o + V(-3.1, .30, -2.6), t0=CUT["cukur"], tone="sky", step=.60, cadence=1.25, turn=.35 * when(m, u, .5, 1.6), gaze=(0, 0))


def lantern_(m, p, t):
    from engine.toon import lantern
    lantern(m, p, roll(.12 * sin(t * 1.8)), 1.1)


# ================================================================== 10. every day, in plain sight
T17 = find("herkesin")
LAST = [w["s"] for w in WORDS if w["w"] == "her"][-1]
FLASH = [("geri1", T17 - .08, 3, "purple", sef3, 3650, 1.), ("geri2", None, 2, "turquoise", sef2, 2400, .7), ("geri3", None, 1, "gold", sef, 42, .2), ("geri4", None, 0, "sky", sef, 8, .08)]
STEP = (LAST - .05 - FLASH[0][1]) / 4


def rewind(i, name, season, tone, chief, day, size):
    s0 = FLASH[0][1] + i * STEP
    tint = (dict(mist=(1., .86, .88, .16), grade=(1.04, 1., .98, .2)), dict(mist=(1., .90, .62, .18), grade=(1.07, 1.02, .88, .3)), dict(mist=(1., .66, .42, .26), grade=(1.08, .95, .84, .35)), dict(mist=(.80, .88, 1.05, .34), grade=(.95, 1., 1.10, .35)))[season]
    e0, e1 = V(1.0, 2.1, 7.8), V(1.75, 2.0, -.5)
    f = lambda j: (tuple(e0 + V(.10, -.02, -.22) * j), tuple(e1), 47 - .6 * j, 0)

    @shot(name, s0, [(0, *f(i)), (STEP, *f(i + 1))], light="noon" if season == 1 else "morning", shadow=((3, 0, -2), 13), caption=.84)
    def draw(m, t, u):
        look(m, season, shine=.30 * max(0., 1 - u / .35), **tint)
        p, q, _ = pusher(m, t, x0=-.35, t0=s0 - .25, tone=tone)
        days(m, day); heap(m, size)
        person(m, t, chief, V(2.6, 0, -3.0), 0, "determined", [(-.35, 1.6, .42), (.35, 1.6, .45)], nod=.12, turn=-.1, gaze=(0, -.6))
        a = u / .4
        star(m, q(-.62, 1.2, -.5) + V(0, 0, .3), rot(-.2), .36 * sin(pi * sat(a)), "white", a)
        drift(m, t, season)


for i, (n, _, se, to, ch, da, si) in enumerate(FLASH):
    rewind(i, n, se, to, ch, da, si)

T18 = LAST - .05
END = max(WORDS[-1]["e"] + 1.55, T18 + 2.8)


@shot("son", T18, [(0, (5.2, 2.3, 3.4), (2.2, 2.35, .0), 47, 2), (1.35, (6.3, 2.2, 3.0), (3.1, 2.35, .0), 47, 1), (2.75, (8.75, .50, 2.35), (5.58, 1.42, -.1), 62, -5)], light="morning", shadow=((3, 0, 0), 13), sd=.2, caption=.82)
def son(m, t, u):
    look(m, 0, **MORN)
    w = WORDS[-1]["e"] - .55
    wink = w < t < w + .55
    p, q, (at, h, H, _) = pusher(m, t, x0=.6, t0=T18, tone="red", mood="wink" if wink else "smile", turn=-.75 * 0 + -.55 * when(m, u, .15, 1.75, .3), gaze=(0, 0))
    if wink:
        a = (t - w) / .5
        twinkle(m, h + H @ V(.30, .04, .66), rot(.75), .20 * sin(pi * sat(a)), a)
    person(m, t, sef, V(1.4, 0, -2.6), .3, "determined", [(-.35, 1.75, .42), (.35, 1.75, .45)], turn=.35, gaze=(.4, -.3))
    heap(m, .02); motes(m, t, p + V(3, 2, 1)); arm(m, 1)
    pour(m, q(.60, 1.14, -.75), t, 1.0, 26, .05, .8, 1.1, size=.016)


# ------------------------------------------------------------------ assembly
def animate(m, t):
    m.shoulder = {-1: V(0, 0, 0), 1: V(0, 0, 0)}
    ACT[m.shot](m, t, t - CUT[m.shot])


def build():
    order = sorted(ORDER, key=lambda n: CUT[n])
    shots = []
    for i, n in enumerate(order):
        k = dict(KW[n]); at = np.asarray(k.pop("at", (0, 0, 0)), float); rig = k.pop("rig", None)
        end = CUT[order[i + 1]] if i + 1 < len(order) else END
        f = min(1., (end - CUT[n]) / KEYS[n][-1][0])        # a fast voice shortens the move instead of cutting it off
        f = f if n in ("sat", "dok", "cukur") else max(f, .62)
        keys = [(CUT[n] + a * f, tuple(at + p), tuple(at + q), *r) for a, p, q, *r in KEYS[n]]
        if rig:                                         # camera travels with the barrow
            c = V(8. + REACH - .92, 0, 0)
            keys = []
            ks = KEYS[n]
            for x in np.linspace(-.1, end - CUT[n] + .1, 9):
                f = ease(0, ks[-1][0], x); mv = V(V0 * x, 0, 0) + c
                keys.append((CUT[n] + x, tuple(mv + lerp(np.asarray(ks[0][1], float), np.asarray(ks[-1][1], float), f)), tuple(mv + lerp(np.asarray(ks[0][2], float), np.asarray(ks[-1][2], float), f)), lerp(ks[0][3], ks[-1][3], f), lerp(ks[0][4], ks[-1][4], f)))
        if keys[-1][0] < end:                           # never stop dead before the cut
            keys = keys + [(end + .3, *keys[-1][1:])]
        shots.append(Shot(n, CUT[n], keys, **k))
    return shots


FADE = [Transition("dissolve", CUT[n], 9) for n in ("yaz", "guz", "kis")]
scene = Scene(length=round(END, 2), fps=60, shots=build(), world=world, animate=animate, cast=CAST, music=0, shader=SHADER, art=art.image,
              caption_words=2, caption_size=.86,
              transitions=(*FADE, Transition("burst", T11 - .06 - 2 / 30, paper="#fff1c4", ink="#b3202c", centre=(.5, .45)),
                           Transition("stencil", FREEZE, 3, "#e8f4ff", "#1b3a78"), Transition("dissolve", CUT["emekli"], 9), Transition("dissolve", CUT["dok"], 9)))
