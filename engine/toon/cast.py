"""The toon cast: round inked heads, bean bodies, thin limbs, one strong silhouette per person."""
from dataclasses import dataclass, replace
from math import cos, pi, sin

import numpy as np

from ..animation import steps
from ..characters import CharacterSpec, _material, _skull
from ..core import V, ease, eye3, lathe, lerp, rot, roll, sat, tilt, unit, up
from .draw import B, bez, shape, tube

SK = "#fff4e2"

HATS = ("", "top", "bowler", "flat", "mob", "scarf", "veil")
HAIR = ("", "receding", "short", "bun", "tufts", "wig")
BEARDS = ("", "chops", "handle", "walrus", "full", "goat", "stub")
GEAR = ("", "monocle", "glasses", "shades", "chain")


@dataclass(frozen=True)
class Who:
    spec: CharacterSpec
    hat: str = ""
    hair: str = "short"
    beard: str = ""
    w: float = .35          # body half width
    L: float = 1.36         # leg length
    size: float = 1.
    gear: str = ""

    def __post_init__(self):
        for value, known in ((self.hat, HATS), (self.hair, HAIR), (self.beard, BEARDS), (self.gear, GEAR)):
            if value not in known:
                raise ValueError(f"{self.spec.name}: {value!r} is not one of {', '.join(filter(None, known))}")


def who(name, style, body, trim, hc, hatc, tie, skin=SK, **k):
    return Who(CharacterSpec(name, style, skin, body, trim, hc, hatc, tie, "#1b1220", "#2a1526", 1.05, (1.0, 1.12), "neutral"), **k)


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
        a = np.linspace(0, 2 * pi, 57)
        ang = np.linspace(0, 1, 13)[:, None] * (1.10 + .78 * (1 - np.cos(a)) / 2 * 1.35)
        r = .575
        q = np.stack((r * np.sin(ang) * np.sin(a), .555 * np.cos(ang), .56 * np.sin(ang) * np.cos(a)), 2)[::-1]
        q = np.concatenate((q[:1] * .9, q))
        m.add(q @ H.T + h, 18, slot, uv=q)
        m.ball(P(0, -.40, -.36), (.14, .20, .10), 18, slot, H)


def act(m, t, w, p, yaw=0., mood=None, hands=None, turn=0., nod=0., lean=0., bank=0., bob=0., feet=None,
        gaze=None, scale=1., id=None, idle=1., sit=False, twist=0., legs=True):
    """Draw one person. Hands are local (x, y, z) or None. Returns a local-to-world function, head and head basis.

    The head holds still unless turn, nod, bank, lean or bob move it. idle only sets the breathing of chest and free hands."""
    spec = w.spec if gaze is None else replace(w.spec, gaze=tuple(gaze))
    s = scale * w.size
    p = np.asarray(p, float)
    first, sole, cont = len(m.v), len(m.soles), len(m.contacts)
    st, slot = _material(m, spec, mood)
    A = rot(yaw)
    ph = (sum(map(ord, spec.name)) % 13) * 1.7
    br = sin(t * 2.3 + ph) * idle
    Bd = A @ rot(twist) @ roll(bank) @ tilt(lean)
    L, wd = w.L - (.55 if sit else 0), w.w
    hip = p + A @ V(0, L + bob, 0)
    head = hip + Bd @ V(0, 1.50, .075)
    H = A @ rot(turn + twist) @ roll(bank * 1.1) @ tilt(nod)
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
        q[:, :, [0, 2]] *= 1 + .014 * br * np.clip(1 - np.abs(q[:, :, 1:2] - .5) / .55, 0, 1)   # the chest breathes
        m.add(q @ Bd.T + hip, 5, slot, uv=q)
    _skull(m, head, H, st, spec, slot)
    m.heads[-1][3] = feet is not None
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
    if w.gear == "monocle":
        c = head + H @ V(.150, -.012, .49)
        a = np.linspace(0, 2 * pi, 22)
        ring = c + (H @ np.stack((.118 * np.cos(a), .118 * np.sin(a), .02 - .07 * np.abs(np.cos(a)) * (np.cos(a) > 0)))).T
        tube(m, ring, .014, 80, 2, 7)
    if w.gear == "glasses":
        for d in (-1, 1):
            c = head + H @ V(.150 * d, -.012, .475)
            a = np.linspace(0, 2 * pi, 20)
            ring = c + (H @ np.stack((.112 * np.cos(a), .112 * np.sin(a), .03 - .06 * np.maximum(0, d * np.cos(a))))).T
            tube(m, ring, .013, 80, 2, 7)
        tube(m, [head + H @ V(-.045, 0, .515), head + H @ V(.045, 0, .515)], .012, 80, 2, 7)
    if w.gear == "shades":
        for d in (-1, 1):
            c = head + H @ V(.150 * d, -.005, .488)
            m.ball(c, (.128, .082, .028), 80, 16, H @ rot(.30 * d), 17, 9)
            tube(m, [c + H @ V(-.05 * d, .03, .030), c + H @ V(.03 * d, -.02, .026)], .008, 80, 17, 6)
            tube(m, [head + H @ V(.26 * d, .02, .44), head + H @ V(.50 * d, .03, .12)], .016, 80, 16, 7)
        tube(m, [head + H @ V(-.05, .02, .515), head + H @ V(.05, .02, .515)], .016, 80, 16, 7)
    if w.gear == "chain":                    # chain of office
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
