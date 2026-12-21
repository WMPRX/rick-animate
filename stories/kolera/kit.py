"""Cast, costumes, acting and props for the Broad Street film."""
from dataclasses import dataclass, replace
from functools import lru_cache
from math import cos, sin, pi
import numpy as np
from engine.core import (V, up, eye3, rot, tilt, roll, align, unit, ease, lerp, sat, lathe, normals, roundmesh)
from engine.characters import CharacterSpec, _material, _skull
from engine.animation import steps
from art import uv

SK = "#fff4e2"


@dataclass(frozen=True)
class Who:
    spec: CharacterSpec
    hat: str = ""
    hair: str = "short"
    beard: str = ""
    w: float = .35
    L: float = 1.36
    size: float = 1.


def who(name, style, body, trim, hc, hatc, tie, skin=SK, **k):
    return Who(CharacterSpec(name, style, skin, body, trim, hc, hatc, tie, "#1b1220", "#2a1526", 1.05, (1.0, 1.12), "neutral"), **k)


snow = who("Snow", "coat", "#38479a", "#d9a441", "#3a2430", "#2d2a50", "#d4283f", hat="top", hair="receding", beard="chops")
snowb = replace(snow, hat="")
baker = who("Martha", "gown", "#c2405a", "#fff3dc", "#8a4526", "#fff0d8", "#f0c069", hat="mob", hair="bun", w=.40)
flat = who("Ned", "apron", "#4f8a86", "#8f5a34", "#6d3a22", "#8a5a34", "#e2c27a", hat="flat", hair="short", beard="stub")
wash = who("Bess", "gown", "#5b61b0", "#f3e6cf", "#e0a13c", "#a9d3c6", "#8fc4b8", hat="scarf", hair="bun", w=.37)
gent = who("Quill", "coat", "#2f7d63", "#f0c65a", "#8b8490", "#24343c", "#7b3fa0", hat="top", hair="short", beard="handle", w=.40)
fat = who("Pomp", "coat", "#7a3f96", "#efe0b0", "#b8562e", "#3c2350", "#e9b13c", hat="top", hair="short", beard="walrus", w=.50, L=1.24)
thin = who("Crane", "coat", "#a8432f", "#e8d9b8", "#4a3a44", "#41262b", "#2f6f8a", hat="bowler", hair="short", beard="goat", w=.29, L=1.62)
prof = who("Prof", "coat", "#7c2b46", "#e6c469", "#ece9ef", "#2a2436", "#35608f", hair="tufts", beard="walrus", w=.42)
sci1 = who("Sage", "coat", "#2d6a78", "#e6d2a0", "#e6e2ea", "#24343c", "#a33448", hair="wig", beard="", w=.38)
sci2 = who("Dome", "coat", "#54519c", "#e2b94f", "#f0ecee", "#2c2a40", "#b03a30", hair="tufts", beard="full", w=.44, L=1.28)
b1 = who("Joe", "apron", "#e9ddc4", "#a5602f", "#5b2f22", "#7b4a2b", "#b9452f", hat="flat", hair="short", beard="walrus", w=.43)
b2 = who("Sam", "apron", "#cf5a37", "#7b4a2b", "#d88a34", "#3f6a72", "#ecd9a8", hat="flat", hair="short", beard="stub", w=.36)
b3 = who("Tom", "apron", "#3f7f95", "#8f5a34", "#2f2230", "#b4552f", "#ecd9a8", hat="", hair="short", beard="handle", w=.39, L=1.5)
b4 = who("Gus", "apron", "#6d8b3f", "#9a5e33", "#9a4a24", "#54402f", "#ecd9a8", hat="flat", hair="short", beard="full", w=.47, L=1.26)
b5 = who("Ike", "apron", "#d9a03a", "#70432b", "#4a2a24", "#8a3d2f", "#ecd9a8", hat="flat", hair="short", w=.34)
sick = who("Pat", "gown", "#cfd6d2", "#eef0ea", "#7a4a2c", "#d9d2c4", "#b9c4c0", skin="#cfe0cb", hair="short", w=.35)
widow = who("Ada", "gown", "#2f2b42", "#4b4560", "#6a4030", "#26223a", "#3b3654", hat="veil", hair="bun", w=.37)
kid = who("Tim", "apron", "#d9573a", "#5b6f8f", "#d08a2f", "#4a6f86", "#f0dca0", hat="flat", hair="short", size=.66)
cen = who("Smoke", "coat", "#6a5a3c", "#d6b45a", "#5a4a4a", "#3a3026", "#4f8a6a", hat="bowler", hair="short", beard="handle", w=.40)
off1 = who("Vestry", "coat", "#8d2433", "#f2d79a", "#ece9ef", "#2a2436", "#2f3d78", hair="wig", beard="walrus", w=.50, L=1.24)
off2 = who("Clerk", "coat", "#2c5d72", "#e6d2a0", "#3a2a30", "#2a2436", "#c98a2c", hair="short", beard="chops", w=.34, L=1.5)
off3 = who("Alder", "coat", "#4d4a86", "#e2b94f", "#f0ecee", "#2c2a40", "#9a2f3c", hair="tufts", beard="handle", w=.42)
CAST = (snow, snowb, baker, flat, wash, gent, fat, thin, prof, sci1, sci2, b1, b2, b3, b4, b5, sick, widow, kid, cen, off1, off2, off3)

# ---------------------------------------------------------------- mesh helpers
def B(m, p, s, k, c=0, R=eye3):
    m.box(np.asarray(p, float), np.asarray(s, float), k, c, R)


def tube(m, path, r, k, c=0, n=10, uvz=None):
    path = np.asarray(path, float)
    r = np.broadcast_to(np.asarray(r, float), len(path))
    ax = unit(np.gradient(path, axis=0))
    ref = V(0, 0, 1) if np.mean(np.abs(ax @ up)) > .72 else up
    x = unit(np.cross(ax, ref)); z = np.cross(x, ax)
    a = np.linspace(0, 2 * pi, n)[None, :, None]
    nn = x[:, None] * np.sin(a) + z[:, None] * np.cos(a)
    q = path[:, None] + r[:, None, None] * nn
    q = np.concatenate((path[:1, None].repeat(n, 1), q, path[-1:, None].repeat(n, 1)))
    nn = np.concatenate((-ax[:1, None].repeat(n, 1), nn, ax[-1:, None].repeat(n, 1)))
    u = q.copy()
    if uvz is not None:
        u[:, :, 2] = uvz
    m.add(q, k, c, n=nn, uv=u)


def bez(a, b, c, n=13):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c


def card(m, p, w, h, name, R=eye3, map_=0, sub=1, rect=(0, 0, 1, 1), k=95, bend=None):
    """Atlas picture on a plane facing local +Z."""
    s, t = np.meshgrid(np.linspace(0, 1, sub + 1), np.linspace(0, 1, sub + 1))
    q = np.stack(((s - .5) * w, (t - .5) * h, s * 0), 2)
    if bend is not None:
        q[:, :, 2] += bend(s, t)
    a0, a1 = uv(name, rect[0], rect[1]), uv(name, rect[2], rect[3])
    u = np.stack((lerp(a0[0], a1[0], s), lerp(a0[1], a1[1], t), s * 0 + map_), 2)
    n = normals(q, False) if bend is not None else np.broadcast_to(V(0, 0, 1), q.shape)
    if n[0, 0, 2] < 0:
        n = -n
    m.add(q @ R.T + p, k, 0, n=n @ R.T, uv=u, closed=False)


def shape(m, p, r, h, k, c=0, R=eye3, n=25, depth=1.):
    m.shape(np.asarray(p, float), r, h, k, c, R, n, depth)


# ---------------------------------------------------------------- the actor
def hair_cap(m, h, H, slot, line, R=(.545, .535, .53), n=57):
    a = np.linspace(0, 2 * pi, n)
    ang = np.linspace(0, 1, 13)[:, None] * line(a)
    q = np.stack((R[0] * np.sin(ang) * np.sin(a), R[1] * np.cos(ang), R[2] * np.sin(ang) * np.cos(a)), 2)[::-1]
    q = np.concatenate((q[:1] * .87, q))
    m.add(q @ H.T + h, 6, slot, uv=q)


def dress_head(m, t, w, h, H, slot):
    P = lambda x, y, z: h + H @ V(x, y, z)
    ball = lambda x, y, z, s, k=6, R=eye3, n=15: m.ball(P(x, y, z), s, k, slot, H @ R, n, 9)
    hr = w.hair
    covered = w.hat in ("top", "bowler", "flat", "mob", "scarf", "veil")
    if hr == "receding":
        # Bald temples either side of a central tuft, thick at the back.
        hair_cap(m, h, H, slot, lambda a: 1.02 + .62 * (1 - np.cos(a)) / 2 * 1.7 - .26 * np.exp(-((np.abs(np.angle(np.exp(1j * a))) - .62) / .25) ** 2))
        if not covered:
            ball(.10, .47, .16, (.30, .10, .24), R=roll(-.25))
            ball(-.16, .47, .10, (.24, .09, .24), R=roll(.3))
    elif hr == "short":
        hair_cap(m, h, H, slot, lambda a: 1.03 + .55 * (1 - np.cos(a)) + .05 * np.cos(5 * a))
    elif hr == "bun":
        hair_cap(m, h, H, slot, lambda a: .98 + .60 * (1 - np.cos(a)) - .13 * np.cos(2 * a))
        ball(0, .12, -.60, (.23, .23, .19))
    elif hr == "tufts":
        for d in (-1, 1):
            for j, (x, y, z, r) in enumerate(((.50, .10, -.02, .15), (.52, -.06, -.10, .15), (.47, .24, -.12, .13), (.42, -.18, -.25, .14))):
                ball(d * x, y, z, (r, r * 1.05, r * 1.1), n=13)
    elif hr == "wig":
        hair_cap(m, h, H, slot, lambda a: .98 + .62 * (1 - np.cos(a)))
        for d in (-1, 1):
            for j in range(4):
                ball(d * (.50 + .02 * j), .16 - .17 * j, .02 - .03 * j, (.13, .095, .16), n=13)
    b = w.beard
    if b == "chops":
        for d in (-1, 1):
            ball(d * .468, -.10, .115, (.085, .235, .155), R=roll(d * .12) @ rot(d * .3))
    if b in ("handle", "walrus", "full"):
        z = .468
        for d in (-1, 1):
            if b == "handle":
                pts = bez(P(0, -.150, z + .02), P(d * .15, -.215, z + .03), P(d * .27, -.085, z - .10), 9)
                tube(m, pts, .05 * np.array([1, 1.05, 1.05, .98, .85, .7, .55, .4, .22]), 6, slot, 9)
            else:
                ball(d * .105, -.165, z - .01, (.135, .062, .065), R=roll(-d * .28))
    if b == "full":
        for x, y, r in ((0, -.42, .19), (-.21, -.37, .17), (.21, -.37, .17), (-.37, -.24, .13), (.37, -.24, .13), (0, -.56, .13)):
            ball(x, y, .36 - .5 * abs(x) ** 1.4, (r, r * 1.05, r * .75))
    if b == "goat":
        ball(0, -.47, .33, (.07, .15, .07))
        for d in (-1, 1):
            tube(m, bez(P(0, -.145, .50), P(d * .1, -.165, .50), P(d * .17, -.24, .44), 7), .022 * np.array([1, 1.1, 1, .9, .8, .6, .3]), 6, slot, 8)
    if b == "stub":
        ball(0, -.505, .10, (.24, .05, .30))
    # hats
    k = w.hat
    if k == "top":
        T = H @ tilt(-.05)
        shape(m, h, [.01, .665, .70, .69, .01], [.265, .262, .285, .318, .322], 18, slot, T, 41)
        q = lathe([.462, .452, .447, .46, .492, .51, .47, .01], [.30, .42, .62, .86, 1.05, 1.10, 1.135, 1.14], 37)
        u = q.copy(); u[:, :, 2] = np.where((q[:, :, 1] > .29) & (q[:, :, 1] < .43), 7., 0)
        m.add(q @ T.T + h, 18, slot, uv=u)
    elif k == "bowler":
        shape(m, h, [.01, .62, .665, .655, .01], [.225, .225, .262, .30, .30], 18, slot, H, 41)
        shape(m, h, [.487, .482, .45, .36, .20, .01], [.27, .45, .60, .71, .765, .78], 18, slot, H, 37)
    elif k == "flat":
        T = H @ tilt(.10)
        shape(m, h + T @ V(0, 0, -.02), [.01, .535, .585, .575, .47, .25, .01], [.215, .215, .28, .37, .46, .505, .515], 18, slot, T, 37)
        m.ball(h + T @ V(0, .235, .47), (.36, .035, .20), 18, slot, T @ tilt(.18), 21, 9)
        m.ball(h + T @ V(0, .515, 0), .05, 18, slot, T, 9, 7)
    elif k == "mob":
        shape(m, h, [.01, .535, .60, .63, .56, .33, .01], [.20, .20, .30, .46, .62, .73, .755], 18, slot, H, 37)
        a = np.linspace(0, 2 * pi, 85)
        f = lambda r, y, wv: np.stack((r * (1 + wv * np.sin(17 * a)) * np.sin(a), y + .03 * np.sin(17 * a + 1), r * (1 + wv * np.sin(17 * a)) * np.cos(a)), 1)
        q = np.stack((f(.50, .24, 0), f(.62, .225, .035), f(.655, .19, .05), f(.61, .17, .05), f(.50, .20, 0)))
        m.add(q @ H.T + h, 18, slot, uv=q)
    elif k in ("scarf", "veil"):
        hair_cap(m, h, H, slot, lambda a: .0 * a + .3) if False else None
        a = np.linspace(0, 2 * pi, 57)
        ang = np.linspace(0, 1, 13)[:, None] * (1.10 + .78 * (1 - np.cos(a)) / 2 * 1.35)
        r = .575
        q = np.stack((r * np.sin(ang) * np.sin(a), .555 * np.cos(ang), .56 * np.sin(ang) * np.cos(a)), 2)[::-1]
        q = np.concatenate((q[:1] * .9, q))
        m.add(q @ H.T + h, 18, slot, uv=q)
        m.ball(P(0, -.40, -.36), (.14, .20, .10), 18, slot, H)
    if w.hat == "" and w.spec.name == "Prof":
        pass


def act(m, t, w, p, yaw=0., mood=None, hands=None, turn=0., nod=0., lean=0., bank=0., bob=0., feet=None,
        gaze=None, scale=1., id=None, idle=1., sit=False, twist=0., legs=True):
    """Draw one person. Hands are local (x, y, z) or None. Returns a local-to-world function, head and head basis."""
    spec = w.spec if gaze is None else replace(w.spec, gaze=tuple(gaze))
    s = scale * w.size
    p = np.asarray(p, float)
    first, sole, cont = len(m.v), len(m.soles), len(m.contacts)
    st, slot = _material(m, spec, mood)
    A = rot(yaw)
    ph = (sum(map(ord, spec.name)) % 13) * 1.7
    br = sin(t * 2.3 + ph) * idle
    Bd = A @ rot(twist) @ roll(bank + .012 * sin(t * 1.5 + ph) * idle) @ tilt(lean)
    L, wd = w.L - (.55 if sit else 0), w.w
    hip = p + A @ V(.018 * sin(t * 1.5 + ph) * idle, L + .012 * br + bob, 0)
    head = hip + Bd @ V(0, 1.50 + .010 * br, .075)
    H = A @ rot(turn + twist) @ roll(bank * 1.1 + .025 * sin(t * 1.9 + ph) * idle) @ tilt(nod)
    style = spec.style
    b = lambda x, y, z: hip + Bd @ V(x, y, z)
    # torso with a coat skirt or a full gown
    if style == "gown":
        sw = .05 * sin(t * 2.1 + ph) * idle
        hem = -L * .80
        r = [.01, wd * 1.92, wd * 1.98, wd * 1.72, wd * 1.30, wd * 1.02, wd * .93, wd * .99, wd * .92, wd * .78, wd * .5, .01]
        y = [hem, hem, hem + .06, hem * .62, hem * .15, .30, .44, .62, .86, 1.02, 1.10, 1.13]
        q = lathe(r, y, 41); q[:, :, 2] *= .88
        f = np.clip(-(q[:, :, 1] - .2) / (L), 0, 1)
        q[:, :, 0] += sw * f
        q *= V(1, 1, 1)
        an = np.arctan2(q[:, :, 0], q[:, :, 2])
        q[:, :, [0, 2]] *= (1 + .035 * np.sin(11 * an) * f)[:, :, None]
        m.add(q @ Bd.T + hip, 5, slot, uv=q)
    else:
        y0 = -.33 if style == "coat" else -.05
        fl = 1.13 if style == "coat" else 1.02
        r = wd * np.array([.02, fl * .96, fl, 1.03, 1.0, .985, .93, .86, .60, .01])
        y = [y0, y0 + .004, y0 + .05, .12, .34, .56, .88, 1.01, 1.095, 1.13]
        q = lathe(r, y, 41); q[:, :, 2] *= .86
        m.add(q @ Bd.T + hip, 5, slot, uv=q)
    _skull(m, head, H, st, spec, slot)
    dress_head(m, t, w, head, H, slot)
    # legs and shoes
    if legs:
        for i, d in enumerate((-1, 1)):
            if feet is None:
                foot, anchor, fA = p + A @ V(.19 * d, 0, .03 * d + (.62 if sit else 0)), 0, A
            else:
                foot, anchor, *q = feet[i]; fA = q[0] if q else A
            toe = foot + fA @ V(.05 * d, 0, .20)
            thigh = b(d * wd * .42, .04 if style != "coat" else -.10, 0)
            ank = foot + up * .10
            if style == "gown" and feet is None:
                thigh = ank + up * .35
            kn = (thigh + ank) / 2 + A @ V(.02 * d, .10 if sit else 0, .10 + max(0., L - .1 - np.linalg.norm(thigh - ank)) * .62 + (.35 if sit else 0))
            tube(m, bez(ank, 2 * kn - (thigh + ank) / 2, thigh, 11), .046, 8, d, 9)
            m.ball((foot + toe) * .5 + up * .085, (.108, .088, .205), 8, 2, fA @ rot(.2 * d), 15, 9)
            m.ball((foot + toe) * .5 + up * .025, (.114, .03, .215), 10, 0, fA @ rot(.2 * d), 15, 7)
            m.soles.append((foot, toe))
            if anchor is not None and feet is not None:
                m.contacts.append((id or spec.name, d, anchor, foot, toe))
    # sleeves and hands
    world = []
    for i, d in enumerate((-1, 1)):
        sh = b(d * wd * .84, .90, .02)
        if hands is not None and hands[i] is not None:
            hand = p + A @ np.asarray(hands[i], float)
        else:
            hand = b(d * (wd + .20 + .015 * br), .12 + .02 * br, .10)
        reach = np.linalg.norm(hand - sh)
        el = (sh + hand) / 2 + Bd @ V(d * (.20 + .12 * sat(1 - reach)), -.16 - .20 * sat(1.05 - reach), -.10)
        path = bez(sh, el, hand, 12)
        wrist = unit(path[-1] - path[-3])
        thick = np.linspace(.105, .078, 12)
        tube(m, path[:-1], thick[:-1], 7, slot, 11)
        tube(m, [path[-3] - wrist * .02, path[-2] + wrist * .02], .098, 7, slot, 11, uvz=9.)
        m.ball(hand, (.098, .098, .098), 19, slot, n=13, m=9)
        th = Bd @ V(-d * .075, .035, .05)
        m.ball(hand + th, (.048, .048, .048), 19, slot, n=9, m=7)
        world.append(hand)
    # accessories
    if spec.name in ("Quill", "Dome"):       # monocle
        c = head + H @ V(.150, -.012, .49)
        a = np.linspace(0, 2 * pi, 22)
        ring = c + (H @ np.stack((.118 * np.cos(a), .118 * np.sin(a), .02 - .07 * np.abs(np.cos(a)) * (np.cos(a) > 0)))).T
        tube(m, ring, .014, 80, 2, 7)
    if spec.name in ("Sage", "Clerk"):       # round spectacles
        for d in (-1, 1):
            c = head + H @ V(.150 * d, -.012, .475)
            a = np.linspace(0, 2 * pi, 20)
            ring = c + (H @ np.stack((.112 * np.cos(a), .112 * np.sin(a), .03 - .06 * np.maximum(0, d * np.cos(a))))).T
            tube(m, ring, .013, 80, 2, 7)
        tube(m, [head + H @ V(-.045, 0, .515), head + H @ V(.045, 0, .515)], .012, 80, 2, 7)
    if spec.name == "Vestry":                # chain of office
        a = np.linspace(-1.15, 1.15, 15)
        for x in a:
            m.ball(b(.30 * sin(x), .62 + .34 * (1 - cos(x)), wd * .83 + .02 - .10 * abs(sin(x))), .042, 80, 2, n=9, m=7)
        m.ball(b(0, .55, wd * .88), (.10, .10, .035), 80, 2, Bd)
    if s != 1:
        for v in m.v[first:]:
            v[:, :3] = p + s * (v[:, :3] - p)
        m.soles[sole:] = [tuple(p + s * (x - p) for x in q) for q in m.soles[sole:]]
        m.contacts[cont:] = [(a, c, e, p + s * (f - p), p + s * (g - p)) for a, c, e, f, g in m.contacts[cont:]]
        head = p + s * (head - p)
        world = [p + s * (x - p) for x in world]
    m.hands = world
    m.chest = p + s * (b(0, .7, wd) - p)
    return (lambda x, y, z: p + s * (A @ V(x, y, z))), head, H


def stride(m, t, w, origin, yaw=0., step=.72, cadence=2.3, run=False, hands=None, id=None, scale=1., phase=0., **k):
    s = scale * w.size
    ph = t * cadence + phase
    A = rot(yaw)
    o = np.asarray(origin, float) + A[:, 2] * ph * step * s
    at = lambda j, d: o + A @ V(.15 * d, 0, ((j + .5) - ph) * step)
    feet = steps(ph, at, contact=.7 if run else 1.)
    sw = cos(ph * pi)
    hs = [(d * (w.w + .16), 1.44 + (.2 if run else 0) + .10 * sw * sw, .10 + d * sw * .42) for d in (-1, 1)]
    if hands is not None:
        hs = [hs[i] if x is None else x for i, x in enumerate(hands)]
    k.setdefault("lean", .16 if run else .05)
    k.setdefault("bob", (.13 if run else .055) * sin(ph * pi) ** 2)
    k.setdefault("bank", .045 * sw)
    r = act(m, t, w, o, yaw, hands=hs, feet=feet, id=id, scale=scale, **k)
    return (*r, o)


# ---------------------------------------------------------------- props
def handle_path(P, R, a=0., n=17):
    """The pump lever, pivoting at the collar. a lifts the grip."""
    q = smooth_path([(0, 0, 0), (.22, .10, 0), (.52, .12, 0), (.80, -.10, 0), (.93, -.50, 0), (.98, -.98, 0), (1.10, -1.10, 0)], n)
    return P + (R @ roll(a) @ q.T).T


def smooth_path(pts, n=17):
    from scipy.interpolate import CubicSpline
    pts = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return CubicSpline(s, pts)(np.linspace(0, s[-1], n))


PIVOT = V(.30, 2.02, 0)
def lever(m, P, R, a=0.):
    q = handle_path(np.asarray(P, float), R, a)
    tube(m, q, np.r_[np.linspace(.085, .062, 13), .06, .075, .085, .05], 80, 4, 12)
    m.ball(q[-1], .088, 80, 4, n=13, m=9)
    m.ball(np.asarray(P, float), (.13, .13, .13), 80, 2, R, 13, 9)
    return q


def pump(m, p, yaw=0., handle=0., s=1., water=None, t=0.):
    """Broad Street's iron pump. handle=None leaves an empty bracket."""
    p = np.asarray(p, float); A = rot(yaw)
    first = len(m.v)
    P = lambda x, y, z: p + A @ V(x, y, z)
    B(m, P(0, .11, .1), (1.7, .22, 1.8), 80, 7, A)
    shape(m, p, [.52, .54, .50, .42, .40], [.20, .30, .40, .46, .52], 80, 1, A)
    shape(m, p, [.36, .345, .33, .33], [.50, 1.0, 1.9, 2.25], 80, 1, A)
    for a in range(10):
        q = rot(a * pi / 5)
        tube(m, [p + A @ q @ V(0, .56, .352), p + A @ q @ V(0, 1.72, .335)], .026, 80, 1, 7)
    for y, r in ((.54, .41), (1.24, .385), (1.76, .39), (2.22, .40)):
        shape(m, p, [r * .8, r, r * 1.03, r, r * .8], [y - .07, y - .05, y, y + .05, y + .07], 80, 2 if y in (1.24, 2.22) else 1, A)
    shape(m, p, [.42, .43, .36, .22, .10, .07, .13, .12, .01], [2.27, 2.33, 2.48, 2.62, 2.68, 2.75, 2.85, 2.95, 3.03], 80, 1, A)
    m.ball(P(0, 3.06, 0), .075, 80, 2)
    tube(m, bez(P(0, 1.50, .28), P(0, 1.60, .74), P(0, 1.20, .78), 11), np.linspace(.115, .09, 11), 80, 1, 12)
    shape(m, P(0, 1.19, .78), [.07, .115, .125, .10], [-.07, -.06, .0, .07], 80, 2, A)
    B(m, P(.34, 2.02, 0), (.12, .34, .30), 80, 1, A)
    if handle is not None:
        lever(m, P(*(PIVOT + V(.10, 0, 0))), A, handle)
    else:
        m.ball(P(.42, 2.02, 0), (.07, .085, .085), 80, 0, A)
    if water:
        n = 16
        y = np.linspace(1.12, .30, n)
        w = np.stack((.02 * np.sin(y * 9 + t * 21), y, .80 + .03 * np.sin(y * 6 + t * 17)), 1)
        tube(m, p + w @ A.T, .055 * water * (1 + .12 * np.sin(np.arange(n) * 2 - t * 30)), 80, 13, 9)
    if s != 1:
        for v in m.v[first:]:
            v[:, :3] = p + s * (v[:, :3] - p)
    return P


def wrench(m, grip, R, s=1.):
    """A long iron pipe wrench. Local +Y runs from grip to jaws."""
    q = lambda x, y, z: np.asarray(grip, float) + s * (R @ V(x, y, z))
    B(m, q(0, .28, 0), s * V(.115, 1.15, .075), 80, 0, R)
    B(m, q(0, .24, 0), s * V(.055, .92, .095), 80, 4, R)
    tube(m, [q(0, -.33, 0), q(0, -.26, 0)], .075 * s, 80, 2, 9)
    B(m, q(-.02, .90, 0), s * V(.24, .20, .13), 80, 27, R)
    B(m, q(-.14, 1.06, 0), s * V(.11, .28, .13), 80, 27, R @ roll(.12))
    B(m, q(.17, 1.02, 0), s * V(.11, .24, .13), 80, 27, R @ roll(-.18))
    tube(m, [q(.06, .74, -.06), q(.06, .74, .06)], .085 * s, 80, 2, 12)
    return q(.02, 1.05, 0)


def bucket(m, p, R=eye3, liquid=99, seed=0, s=1., handle=True):
    p = np.asarray(p, float)
    shape(m, p, s * np.array([.01, .20, .22, .28, .29, .26, .24, .01]), s * np.array([0, 0, .02, .42, .44, .43, .36, .36]), 80, 5, R, 21)
    for y in (.08, .33):
        r = .22 + .06 * y / .42 + .012
        shape(m, p, s * np.array([r, r + .012, r]), s * np.array([y - .03, y, y + .03]), 80, 0, R, 21)
    shape(m, p, s * np.array([.25, .01]), s * np.array([.375, .378]), liquid, seed, R, 21)
    if handle:
        a = np.linspace(0, pi, 15)
        tube(m, p + s * (R @ np.stack((.28 * np.cos(a), .40 + .30 * np.sin(a), 0 * a))).T, .015 * s, 80, 0, 7)


def lantern(m, p, R=eye3, s=1.):
    p = np.asarray(p, float)
    q = lambda x, y, z: p + s * (R @ V(x, y, z))
    shape(m, p, s * np.array([.01, .15, .15, .12]), s * np.array([-.46, -.46, -.42, -.40]), 80, 0, R, 9)
    shape(m, p, s * np.array([.095, .115, .095]), s * np.array([-.40, -.27, -.14]), 80, 21, R, 13)
    shape(m, p, s * np.array([.16, .15, .05, .01]), s * np.array([-.14, -.11, 0, .02]), 80, 0, R, 9)
    for a in range(4):
        c, d = .13 * cos(a * pi / 2 + .78), .13 * sin(a * pi / 2 + .78)
        tube(m, [q(c, -.42, d), q(c, -.12, d)], .012 * s, 80, 0, 6)
    a = np.linspace(0, pi, 11)
    tube(m, np.array([q(.09 * cos(x), .0 + .10 * sin(x), 0) for x in a]), .012 * s, 80, 0, 6)


def mug(m, p, R=eye3, s=1., foam=1., seed=18):
    p = np.asarray(p, float)
    q = lambda x, y, z: p + s * (R @ V(x, y, z))
    shape(m, p, s * np.array([.01, .15, .155, .15, .16, .145, .01]), s * np.array([0, 0, .04, .26, .35, .34, .33]), 80, seed, R, 19)
    for y in (.03, .30):
        shape(m, p, s * np.array([.15, .172, .15]), s * np.array([y - .025, y, y + .025]), 80, 27, R, 19)
    a = np.linspace(-1.3, 1.3, 11)
    tube(m, np.array([q(.13 + .13 * cos(x), .17 + .11 * sin(x), 0) for x in a]), .027 * s, 80, 27, 8)
    if foam:
        for j in range(6):
            a = j * 2.4
            m.ball(q(.08 * cos(a), .35 + .035 * (j % 3), .08 * sin(a)), .078 * s * foam, 80, 17, n=11, m=8)


def barrel(m, p, R=eye3, s=1., c=5):
    p = np.asarray(p, float)
    r = np.array([.01, .40, .43, .50, .53, .50, .43, .40, .37, .01]); y = np.array([0, 0, .06, .36, .62, .88, 1.18, 1.24, 1.20, 1.20])
    shape(m, p, s * r, s * y, 80, c, R, 25)
    for h in (.14, .38, .86, 1.10):
        q = np.interp(h, y[1:8], r[1:8]) + .014
        shape(m, p, s * np.array([q - .01, q + .006, q + .006, q - .01]), s * np.array([h - .05, h - .04, h + .04, h + .05]), 80, 0, R, 25)
    for a in range(12):
        t = a * pi / 6
        tube(m, [p + s * (R @ rot(t) @ V(0, .15 + (z) * .95, np.interp(.15 + z * .95, y[1:8], r[1:8]) + .002)) for z in np.linspace(0, 1, 7)], .007 * s, 80, 6, 5)


def gaslamp(m, p, on=1):
    p = np.asarray(p, float)
    shape(m, p, [.25, .26, .16, .10, .075, .075, .11, .06], [0, .22, .40, .55, .9, 4.2, 4.3, 4.4], 80, 0, n=13)
    tube(m, [p + V(-.45, 4.05, 0), p + V(.45, 4.05, 0)], .035, 80, 0, 8)
    shape(m, p, [.13, .27, .27], [4.42, 5.05, 5.06], 94, on, n=7)
    for a in range(6):
        c, s = cos(a * pi / 3), sin(a * pi / 3)
        tube(m, [p + V(.14 * c, 4.42, .14 * s), p + V(.28 * c, 5.06, .28 * s)], .02, 80, 0, 6)
    shape(m, p, [.34, .34, .15, .10, .01], [5.05, 5.10, 5.36, 5.50, 5.62], 80, 0, n=7)


def pencil(m, tip, d, s=1.):
    d = unit(np.asarray(d, float)); tip = np.asarray(tip, float)
    tube(m, [tip, tip + d * .10 * s], np.array([.004, .035]) * s, 80, 3, 9)
    tube(m, [tip, tip + d * .035 * s], np.array([.004, .014]) * s, 80, 16, 9)
    tube(m, [tip + d * .10 * s, tip + d * .78 * s], .036 * s, 80, 4, 9)
    tube(m, [tip + d * .78 * s, tip + d * .86 * s], .038 * s, 80, 2, 9)


def candle(m, p, t, h=.42):
    p = np.asarray(p, float)
    shape(m, p, [.01, .20, .22, .20, .07, .07], [0, 0, .03, .05, .05, .13], 80, 2, n=17)
    shape(m, p, [.065, .068, .06, .01], [.10, .13 + h * .5, .13 + h, .13 + h], 80, 3, n=13)
    f = 1 + .13 * sin(t * 17) + .08 * sin(t * 29)
    c = p + V(0, .15 + h, 0)
    shape(m, c, [.01, .035, .045, .028, .001], [0, .03 * f, .07 * f, .14 * f, .23 * f], 102, 0, roll(.10 * sin(t * 9)), 11)
    return c + V(0, .1, 0)


def smoke(m, o, t, r=1., kind=5, n=26, rise=2.6, drift=.7, a=.5, seed=0):
    f = np.arange(n) / n
    u = (f + t * .33) % 1
    m.air.emit(np.asarray(o) + r * np.stack((drift * u * u + .16 * np.sin(9 * f * 6 + u * 5 + seed), u * rise, .16 * np.cos(f * 31 + u * 4)), 1),
               r * (.12 + .46 * u), a * np.sin(pi * np.clip(u * 1.02, 0, 1)) ** .8, kind, f)


def miasma(m, c, size, t, n=46, a=.42, kind=4, r=1., seed=1):
    g = np.random.default_rng(seed).random((5, n))
    sz = np.asarray(size, float)
    q = (g[:3].T - .5) * sz
    q[:, 0] = (q[:, 0] + t * .35 * (0.4 + g[3]) + sz[0] / 2) % sz[0] - sz[0] / 2
    q[:, 1] += .18 * np.sin(t * .9 + g[4] * 9)
    edge = 1 - np.abs(q[:, 0]) / (sz[0] / 2)
    m.air.emit(np.asarray(c) + q, r * (.55 + .75 * g[3]), a * np.minimum(1, edge * 3) * (.5 + .5 * g[4]), kind, g[4])
