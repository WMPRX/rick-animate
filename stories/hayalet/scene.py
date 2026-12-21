"""HAYALET ORDU. 47 shots on the narration clock.

Every shot is one function. t = seconds since that shot began, T = narration time.
"""
import json
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]

import kit
from engine.animation import motion, steps
from engine.camera import Shot
from engine.core import V, align, ease, eye3, lerp, roll, rot, sat, tilt, unit, up
from engine.scene import Scene
from kit import *  # noqa: F403
from props import *  # noqa: F403
import sets  # noqa: F401  registers the worlds

LENGTH = 94.9
stand = motion.stand
PLAN = []


def shot(name, start, where, light, *cams, shadow=((0, 0, 0), 24), sd=.16, rim=.8):
    """cams = (fraction of the shot, eye, aim, vertical fov[, bank])."""
    def keep(fn):
        PLAN.append(dict(name=name, start=start, where=where, light=light, cams=cams, shadow=shadow, sd=sd, rim=rim, fn=fn))
        return fn
    return keep


def pulse(t, a, b):
    return sin(pi * ease(a, b, t))


def hop(t, at, d=.45, amp=1.0):
    """Damped wobble after an impact."""
    u = t - at
    return 0 if u < 0 else amp * np.exp(-u / d * 1.6) * sin(u * 17)


def march(m, clock, spec, origin, yaw=0, stride=.66, cadence=2.3, hands=None, scale=1, id=None, mood=None, **kw):
    """Walk with free hand targets. hands(o, A) gives two world points."""
    phase = clock * cadence
    A = rot(yaw)
    origin = np.asarray(origin, float)
    feet = steps(phase, lambda j, d: origin + A @ V(.17 * d, 0, (j + .5) * stride))
    o = origin + A[:, 2] * phase * stride
    s = cos(phase * pi)
    grips = hands(o, A) if hands else [o + A @ V(.50 * d, 1.50 + .13 * s * s, .10 + d * s * .46) for d in (-1, 1)]
    if scale != 1:
        # the whole rig is scaled about its moving origin, so plant in unscaled space
        feet = [(o + (f[0] - o), None) for f in feet]
    kw.setdefault("lean", .05)
    kw.setdefault("bob", .06 * sin(phase * pi) ** 2)
    kw.setdefault("bank", .05 * s)
    return stand(m, clock, spec, o, yaw, mood or spec.expression, grips, scale, feet=feet, id=id, **kw), o


def glide(m, t, spec, path, spans, mood, hands, scale=1, twist=None, **kw):
    """Shift ground with real little steps. path(t) gives the body, spans = (from, to, steps)."""
    twist = twist or (lambda q: 0)
    phase, when = 0.0, [spans[0][0]]
    for a, b, k in spans:
        phase += k * sat((t - a) / (b - a))
        when += [b if n >= k - 1 else a + (n + .5) / k * (b - a) for n in range(1, k + 1)]

    def tm(n):
        return when[int(np.clip(n, 0, len(when) - 1))]
    feet = steps(phase, lambda n, d: path(tm(n)) + scale * (rot(twist(tm(n))) @ V(.194 * d, 0, .056 * d)), lambda n: twist(tm(n)))
    p = path(t)
    feet = [(p + (f[0] - p) / scale, *f[1:]) for f in feet]
    return stand(m, t, spec, p, twist(t), mood, hands, scale, feet=feet, **kw)


def sweat(m, head, H, t, n=3):
    for i in range(n):
        u = (t * 1.3 + i / n) % 1
        d = -1 if i % 2 else 1
        ball(m, head + H @ V(d * (.56 + .35 * u), .30 + .35 * u - .9 * u * u, .30), V(.04, .062, .04) * (1 - .5 * u), "#8fdcff", RUB, ink=.012, n=9, r=7)


def bang(m, p, t, col="#ffd24d", s=1.0, n=7):
    """Short comic impact lines."""
    if 0 <= t < .30:
        u = t / .30
        for i in range(n):
            R = roll(2 * pi * i / n + .2)
            rod(m, p + R @ V(0, s * (.25 + .55 * u), 0), p + R @ V(0, s * (.45 + .75 * u) , 0), .035 * s * (1 - u) + .004, col, GLOW, 0, 6)


def dust(m, p, t, size=1.6):
    m.air.powder(p, t, size)


def lift(p, x=.34, y=3.5, z=.1):
    return [p + V(-x, y, z), p + V(x, y, z)]


# ================================================================= 1. The carry
CREW = ((kaptan, -1.05, 2.5, "grit"), (ressam, 1.05, 2.5, "squint"), (dekor, -1.05, -2.2, "squint"), (sesci, 1.05, -2.2, "grit"))
STRIDE, CAD = .62, 2.2
SPEED = STRIDE * CAD


def carry(m, clock, z0, moods=None, goose_on=False, bounce=1.0):
    base = V(0, 0, z0)
    y = 3.52 + .06 * bounce * abs(sin(clock * CAD * pi))
    heads = []
    for i, (s, x, z, mood) in enumerate(CREW):
        # everyone steps together; hands stay on the belly of the tank
        (h, H), o = march(m, clock, s, base + V(x, 0, z), 0, STRIDE, CAD, lambda o, A: [V(o[0] - .36, y + .03, o[2] + .1), V(o[0] + .36, y + .03, o[2] + .1)],
                          mood=(moods or {}).get(s.name, mood), nod=.05, turn=.10 * sin(clock * 2 + i))
        heads.append((h, H))
    c = V(0, y, z0 + clock * SPEED)
    BALLOON.put(m, c, roll(.018 * sin(clock * CAD * pi)), warp=soft(clock, wob=.012))
    if goose_on:
        goose(m, c + V(.2, 3.42, -.15), .0, clock, 1.15, look=.5 * sin(clock * 2.1), flap=.35 * max(0, sin(clock * 7)))
    return c, heads


Z0 = -9.0


@shot("tasi", 0, "field", "front", (0, (2.7, .75, 5.4), (-.65, 3.35, -6), 56, 2), (1, (2.3, 1.05, 4.9), (-.35, 3.2, -4), 56, -1), shadow=((0, 0, -3), 22))
def s01(m, t, T):
    signpost(m, V(-2.50, 0, -4.4), 0, 1.75, 1.55, 1.70, .22)
    c, heads = carry(m, T, Z0)
    for h, H in heads[:2]:
        sweat(m, h, H, T)


@shot("yuz", 2.50, "field", "front", (0, (-1.0, 2.5, 3.3), (0, 3.0, -3.1), 50), (1, (.8, 2.35, 5.4), (0, 3.05, -.9), 48, 2), shadow=((0, 0, -3), 22))
def s02(m, t, T):
    c, heads = carry(m, T, Z0)
    for h, H in heads:
        sweat(m, h, H, T)


@shot("birak", 4.32, "field", "front", (0, (9.2, 7.2, 13.5), (0, 2.5, -.5), 50, 2), (1, (7.6, 5.4, 15), (.2, 1.7, 3.4), 50, 0), shadow=((0, 0, 1), 24))
def s03(m, t, T):
    stop = 5.60
    signpost(m, V(-5.0, 0, -.6), 0, 1.75, 1.55, 1.70, .5)
    if T < stop:
        carry(m, T, Z0)
        return
    zc = Z0 + stop * SPEED
    u = sat((T - stop - .08) / .62)
    crouch = pulse(T, stop - .02, stop + .16)
    heave = ease(stop + .05, stop + .22, T) - ease(stop + .5, stop + .9, T)
    for i, (s, x, z, mood) in enumerate(CREW):
        p = V(x, 0, zc + z)
        hy = 3.5 + .30 * heave - .3 * crouch
        g = [p + V(-.36, hy, .1 + .8 * heave), p + V(.36, hy, .1 + .8 * heave)]
        w = ease(stop + .7, stop + 1.1, T)
        rest = [p + V(-.52, 1.55, .12), p + V(.52, 1.55, .12)]
        g = [lerp(a, b, w) for a, b in zip(g, rest)]
        stand(m, T, s, p, 0, "smile" if w > .5 else mood, g, bob=-.28 * crouch, lean=.10 * heave)
    y = 3.52 * (1 - u) + 2.3 * 4 * u * (1 - u) * .42
    c = V(0, max(0, y - .25 * crouch), zc + 7.2 * u)
    j = hop(T, stop + .70, .42, .055)
    BALLOON.put(m, c + up * abs(hop(T, stop + .70, .30, .34)), tilt(-.10 * sin(pi * u)), warp=soft(T, 1 - abs(j) * 1.6, j))
    dust(m, V(0, .2, zc + 7.2), T - stop - .70, 3.0)
    for i, (x, z) in enumerate(((-2.2, 4.5), (2.2, 4), (2.2, -4), (-2.2, -4))):
        dust(m, V(x, .1, zc + 7.2 + z), T - stop - .70, 1.5)


# ================================================================= 2. The witnesses
def far_crew(m, T):
    BALLOON.put(m, V(0, 0, 5.3), eye3)
    for i, (s, x, z, mood) in enumerate(CREW):
        p = V(x * 2.9 + (.3 if i > 1 else 0), 0, 8.0 - .8 * (i > 1))
        stand(m, T + i, s, p, -.25 * x, "smile", [p + V(-.50, 1.5, .2), p + V(.55, 1.5 + (1.6 if i == 1 else 0), .2)])


@shot("koylu", 7.02, "field", "front", (0, (.9, 4.2, 35.6), (-.1, 2.5, 20), 47), (1, (.1, 3.8, 34.2), (0, 2.45, 20), 45), shadow=((0, 0, 18), 26))
def s04(m, t, T):
    far_crew(m, T)
    look = ease(8.05, 8.4, T)
    a, b = V(-1.25, 0, 26.5), V(1.05, 0, 26.6)
    stand(m, T, koylu, a, pi, "surprised", [a + V(.55, 1.35, -1.2), a + V(-.5, 1.42, -1.2)], turn=-.85 * look, lean=.12)
    stand(m, T, kadin, b, pi, "surprised", [b + V(.5, 1.42, -1.2), b + V(-.35, 1.42, -1.2)], turn=.85 * look, lean=.12)
    goose(m, V(0, 1.42, 25), pi + .5 * sin(T * 2), T, .75)


@shot("saskin", 9.00, "field", "back", (0, (-.4, 2.5, 18.6), (0, 2.55, 26.5), 47), (1, (0, 2.6, 19.9), (0, 2.72, 26.5), 46), shadow=((0, 0, 24), 18))
def s05(m, t, T):
    a, b = V(-1.0, 0, 26.4), V(1.0, 0, 26.4)
    r = ease(9.05, 9.3, T) * (1 - ease(9.95, 10.15, T))
    rub = .06 * sin(T * 24) * r
    h = [a + V(-.17 * d * 1.0 + rub, 2.83, -.60) for d in (-1, 1)]
    low = [a + V(-.55 * d, 1.45, -1.2) for d in (-1, 1)]
    stand(m, T, koylu, a, pi, "blink" if r > .5 else "surprised", [lerp(p, q, r) for p, q in zip(low, h)], nod=.12 * r, lean=.10 - .16 * ease(10.15, 10.35, T))
    c = ease(9.3, 9.6, T)
    stand(m, T, kadin, b, pi, "surprised", [lerp(b + V(.5, 1.45, -1.2), b + V(.42, 2.32, -.45), c), lerp(b + V(-.4, 1.45, -1.2), b + V(-.34, 2.26, -.5), c)], turn=.2 * sin(T * 3), bank=.05 * sin(T * 5))
    goose(m, V(0, 1.42, 25.05), pi, T, .75, look=.6 * sin(T * 4))


@shot("akil", 10.72, "field", "back", (0, (.6, 2.75, 19.6), (0, 2.65, 26.5), 45, 1), (1, (-.4, 2.7, 19.3), (0, 2.6, 26.5), 45, -2), shadow=((0, 0, 24), 18))
def s06(m, t, T):
    a, b = V(-1.0, 0, 26.4), V(1.0, 0, 26.4)
    # Marcel studies the bottle, then empties it
    p = ease(11.55, 11.95, T)
    g = a + V(-.35, 2.05, -1.0)
    R = roll(lerp(0, 2.35, p)) @ rot(.2)
    stand(m, T, koylu, a, pi, "sad" if p > .4 else "deadpan", [a + V(.55, 1.45, -1.1), g], nod=.20, turn=.28)
    turned(m, g + R @ V(0, -.32, 0), [.001, .145, .15, .14, .055, .055, .07, .07, .001], [0, 0, .06, .52, .70, .92, .92, .99, .99], "#2f6b3c", RUB, R, .03, 17)
    decal(m, g + R @ V(0, -.05, 0) + V(0, 0, -.155), .20, .22, 6, rot(pi) @ roll(-lerp(0, 2.35, p)))
    if p > .7:
        n = g + R @ V(0, .68, 0)
        tube(m, [n, n + V(.02 * sin(T * 30), -.5, 0), n + V(.03, -1.9, 0)], [.045, .055, .04], "#a01f3c", RUB, .015, 7)
    # Odette draws the international sign for crazy
    w = T * 11
    f = b + V(-.80 + .13 * cos(w), 2.98 + .13 * sin(w), -.32)
    stand(m, T, kadin, b, pi, "wink" if T > 11.8 else "deadpan", [b + V(.5, 1.45, -1.1), f], turn=-.10, bank=-.09)
    a_ = np.linspace(0, 5 * pi, 50) + w
    rr = np.linspace(.04, .30, 50)
    tube(m, np.stack((b[0] - 1.02 + rr * np.cos(a_), 3.42 + rr * np.sin(a_), 0 * a_ + 25.9), 1), .022, "#ffffff", GLOW, 0, 6)
    goose(m, V(0, 1.42, 25.05), pi, T, .75, look=.8 * sin(T * 6))


# ================================================================= 3. A real one weighs forty tons
SCALE = V(0, 0, -2)


def weigher(m, needle, squash=0):
    puff(m, SCALE + V(0, .20 - .08 * squash, 0), (5.6, .34, 8.8), "#c94a3a", METAL, e=.08, ink=.055)
    puff(m, SCALE + V(0, .05, 0), (6.4, .22, 9.6), "#4a4148", METAL, e=.08, ink=.055)
    D = SCALE + V(-3.9, 0, 4.4)
    rod(m, D, D + up * 2.35, .20, "#c94a3a", METAL, .045)
    A = rot(.36)
    c = D + up * 3.55
    turned(m, c, [.001, 1.20, 1.24, 1.20], [-.14, -.14, 0, .10], "#c94a3a", METAL, A @ tilt(pi / 2), .05, 41)
    disc(m, c + A @ V(0, 0, .11), 1.13, 4, A)
    a = pi * (1.18 - 1.36 * needle / 40)
    d = A @ V(cos(a), sin(a), 0)
    o = c + A @ V(0, -.055, .15)
    rod(m, o - .18 * d, o + .80 * d, .035, "#d3302b", MAT, .016, 8, .012)
    ball(m, o, .085, "#24151f", MAT, ink=0, n=11, r=7)
    return c, A


@shot("kantar", 12.68, "field", "front", (0, (4.4, 1.0, 12.2), (.3, 5.4, -1.6), 58, 3), (.55, (4.3, 1.1, 12.0), (.25, 3.4, -1.6), 56, 1), (1, (3.6, 1.7, 12.4), (.15, 2.8, -1.6), 52, 0), shadow=((0, 0, -1), 20))
def s07(m, t, T):
    land = 14.24
    u = (land - T)
    y = 11 * max(0, u) ** 1.7 if T < land else abs(hop(T, land, .12, .16))
    weigher(m, 1 + 24 * ease(land, 15.2, T) + hop(T, land + .1, .3, 5), ease(land, land + .06, T))
    STEEL.put(m, SCALE + V(0, .38 + y, 0), rot(0) @ tilt(.05 * hop(T, land, .2, 1)))
    if T >= land - .02:
        for i in range(8):
            a = i * pi / 4
            dust(m, SCALE + V(4.2 * sin(a), .25, 5.6 * cos(a)), (T - land) / 1.1, 2.6)
    p = V(3.35, 0, 4.6)
    j = max(0, hop(T, land, .35, .5))
    stand(m, T, ressam, p + up * j, -.5, "surprised", [p + V(-.6, 2.6 + j, .4), p + V(.6, 2.6 + j, .4)] if T > land else None, nod=-.45 * (1 - ease(land - .3, land, T)), id="r")
    if j > 0:
        m.contacts.clear()                  # both boots are off the ground


@shot("kadran", 15.36, "field", "front", (0, (-2.1, 3.2, 7.4), (-3.75, 3.5, 2.4), 45, -2), (1, (-2.7, 3.45, 5.9), (-3.8, 3.52, 2.4), 43, 2), shadow=((0, 0, -1), 20))
def s08(m, t, T):
    n = 25 + 15.6 * ease(15.36, 15.86, T) + hop(T, 15.80, .5, 1.6)
    c, A = weigher(m, n, 1)
    STEEL.put(m, SCALE + V(0, .38, 0))
    v = T - 15.86
    if v > 0:
        for i in range(5):
            a = -.6 + i * .55
            q = c + A @ V(cos(a) * (1 + 2.4 * v), 1 + (2.6 + sin(i * 3)) * v - 5 * v * v, .3 + v)
            s = np.linspace(0, 8 * pi, 40)
            B = rot(i) @ tilt(9 * v + i)
            tube(m, q + np.stack((.07 * np.cos(s), .007 * s - .1, .07 * np.sin(s)), 1) @ B.T, .014, "#aab4bd", METAL, .010, 5)
        for i in range(3):
            m.air.smoke(c + A @ V(-.5 + .5 * i, 1.1, 0), T, .35)


@shot("itme", 16.36, "field", "front", (0, (1.6, 6.6, 9.4), (-3.9, 1.5, -1.6), 48, 2), (1, (.4, 6.0, 8.0), (-4.4, 1.55, -1.6), 48, -1), shadow=((-2, 0, -1), 20))
def s09(m, t, T):
    STEEL.put(m, V(.6, 0, -2), rot(pi / 2) @ tilt(.004 * sin(T * 40)))
    out = ease(17.95, 18.25, T)
    for i, (s, mood) in enumerate(((dekor, "grit"), (kaptan, "squint"), (sesci, "squint"), (ressam, "grit"))):
        k = i // 2
        p = V(-5.0 - .25 * (i % 2), 0, -3.65 + 1.22 * i)
        run = T * 3.4 + i * .5
        A = rot(pi / 2 - .12)
        feet = []
        for d in (-1, 1):
            w = (run + (d + 1) / 2) % 1
            slip = lerp(.15 - 1.15 * w, -.25 + .3 * d, out)
            feet.append((p + A @ V(.18 * d, .20 * max(0, sin(2 * pi * w)) * (1 - out), slip), None))
        ph = [V(-3.05, 1.65 + .35 * (d + 1) / 2, p[2] * .72 - .5 + .24 * d) for d in (-1, 1)]
        down = [p + A @ V(.30 * d, .72, .55) for d in (-1, 1)]
        h, H = stand(m, T, s, p, pi / 2 - .12, "sad" if out > .5 else mood, [lerp(q, r, out) for q, r in zip(ph, down)],
                     feet=feet, lean=lerp(.50, .34, out), bob=lerp(-.14 + .04 * sin(T * 21 + i), -.42 + .05 * sin(T * 9 + i), out), nod=lerp(-.1, .28, out), turn=-.55 * (1 - .5 * out))
        sweat(m, h, H, T + i * .3, 4)
        if out < .5:
            dust(m, p + A @ V(0, .05, -.7), (T * 1.7 + i * .3) % 1, .55)


# ================================================================= 4. Rubber
@shot("tiktik", 19.02, "field", "front", (0, (5.6, 2.6, 10.4), (1.6, 2.0, .3), 47, 1), (1, (5.3, 2.4, 7.9), (2.35, 2.2, .5), 45, -1), shadow=((0, 0, 0), 14))
def s10(m, t, T):
    # knock, knock, then a finger that sinks far too deep
    p = V(3.65, 0, .55)
    knock = max(pulse(T, 19.35, 19.52), pulse(T, 19.62, 19.80))
    push = ease(20.05, 20.45, T) - ease(21.1, 21.3, T)
    tip = V(1.85, 2.15, 1.0)
    hand = tip + V(.48 - .30 * knock - .62 * push, 0, 0)
    d = V(-.75 * push - .06 * knock, 0, 0)
    BALLOON.put(m, V(-.3, 0, .2), rot(.28), warp=soft(T, 1, .03 * knock + abs(hop(T, 19.8, .4, .03)), poke=(V(1.75, 2.1, .3), .62, rot(-.28) @ d)))
    stand(m, T, ressam, p, -.62, "smile" if T < 20.1 else "wink" if T > 20.7 else "surprised", [hand, p + V(.55, 1.45, .3)], turn=lerp(-.35, .45, ease(20.55, 20.8, T)), lean=.10 + .10 * push)
    bang(m, tip + V(.1, .25, .3), T - 19.44, s=.7)
    bang(m, tip + V(.1, .25, .3), T - 19.71, s=.7)


@shot("pompa", 21.34, "field", "front", (0, (3.6, 1.6, 10.8), (-.3, 1.5, 0), 52, -2), (1, (2.4, 2.3, 10.2), (-.3, 1.9, 0), 50, 1), shadow=((0, 0, 0), 14))
def s11(m, t, T):
    v = (T - 21.34) * 2.9
    f = (np.floor(v) + ease(.35, .95, v % 1)) / 3.4
    air = .06 + .94 * sat(f)
    BALLOON.put(m, V(-1.0, 0, -1.2), rot(.5), warp=soft(T, air, .03 * sin(T * 20) * (1 - air) + .02))
    p = V(2.15, 0, 1.9)
    down = ease(.35, .9, v % 1) - ease(.93, 1.0, v % 1) if v % 1 > 0 else 0
    y = 1.62 - .62 * down
    g = p + V(0, y, .62)
    rod(m, p + V(0, .02, .62), p + V(0, .86, .62), .11, "#d8453a", METAL, .03)
    rod(m, p + V(0, .8, .62), g, .035, "#aab4bd", METAL, .015)
    rod(m, g - V(.36, 0, 0), g + V(.36, 0, 0), .05, "#8a5f38", WOOD, .025)
    tube(m, [p + V(0, .08, .62), p + V(-.7, .05, .2), p + V(-1.6, .06, -.9), V(-.2, .3, -.9)], .045, "#2a2529", RUB, .02)
    h, H = stand(m, T, dekor, p, .12, "grit", [g - V(.30, 0, 0), g + V(.30, 0, 0)], bob=-.10 - .34 * down, lean=.16 + .26 * down, nod=.15)
    sweat(m, h, H, T)


@shot("gaga", 22.62, "field", "front", (0, (6.2, 1.9, 8.2), (1.9, 1.75, .9), 48, 0), (.35, (5.4, 1.7, 7.2), (2.0, 1.65, .9), 46, -1), (1, (4.6, 2.7, 11.0), (1.0, 2.0, 1.0), 48, 1), shadow=((0, 0, 0), 14))
def s12(m, t, T):
    hit = 23.16
    peck = ease(hit - .16, hit, T) * (1 - ease(hit + .10, hit + .28, T))
    leak = ease(hit + .15, 24.75, T)
    BALLOON.put(m, V(-.8, 0, .6), rot(.42), warp=soft(T, 1 - .30 * leak, .02 * leak + abs(hop(T, hit, .3, .03)), droop=1.25 * leak, poke=(V(1.9, 1.2, .8), .5, V(-.18 * peck, 0, 0))))
    walk = ease(22.62, 23.0, T)
    goose(m, V(3.25 - .42 * walk, 0, 1.55), -pi / 2 + .1 + 1.3 * ease(23.7, 23.95, T), T, 1.15, peck=peck, flap=pulse(T, hit + .1, hit + .7), look=0, beak=.12 * pulse(T, 24.0, 24.5))
    if T > hit:
        for i in range(12):
            u = ((T - hit) * 2.3 + i / 12) % 1
            if T - hit > u / 2.3:
                m.air.emit(V(1.55 + 1.6 * u, 1.2 + .5 * u + .1 * sin(i * 5 + T * 9), .95 + .3 * u), .05 + .17 * u, .85 * (1 - u) * (1 - .5 * leak), 1, i / 12)
    p = V(1.9, 0, -2.3)
    stand(m, T, kaptan, p, .25, "surprised" if hit < T < 23.95 else "deadpan", [p + V(-.5, 1.45, .2), lerp(p + V(.5, 1.45, .2), p + V(.12, 2.95, .62), ease(24.1, 24.35, T))],
          turn=lerp(.3, .1, ease(23.6, 24, T)), nod=.22 * ease(24.1, 24.4, T))


# ================================================================= 5. The crew
LINE = ((dekor, -1.98), (kaptan, -.66), (ressam, .66), (sesci, 1.98))


def lineup(m, T, off):
    for i, (s, x) in enumerate(LINE):
        p = V(x, 0, -1.2 + .45 * abs(x) / 2.1)
        dt = T - off - .05 * i
        salute = 1 - ease(-.25, .05, dt)
        if dt > 0:
            m.bare = getattr(m, "bare", ()) + (s.name,)
        smile = {"Dekorcu": "wink", "Kaptan": "deadpan", "Ressam": "laugh", "Sesci": "smile"}[s.name]
        hand = lerp(p + V(.62, 1.35, .15), p + V(.62, 3.03, .42), salute)
        if dt > 0:
            hand = lerp(hand, p + V(.72, 3.2, .35), pulse(dt, 0, .5))
        h, H = stand(m, T + i, s, p, -.05 * x, smile if dt > .1 else "deadpan", [p + V(-.52, 1.40, .1), hand], bob=.05 * pulse(dt, 0, .3))
        if 0 < dt < 1.4:
            q = h + V(.25 * sin(i * 2.2) * dt * 3, 7.2 * dt - 6.5 * dt * dt, .15 * dt)
            wide_helmet(m, q, rot(dt * 5) @ roll(dt * (7 + i)), s.hat, 3 if s is kaptan else 0)


@shot("dizi", 24.96, "studio", "warm", (0, (-1.0, 1.5, 11.0), (0, 2.35, -1), 47, -1), (1, (.2, 2.2, 9.6), (0, 2.45, -1), 47, 0), shadow=((0, 0, 0), 12), sd=0.18)
def s13(m, t, T):
    lineup(m, T, 27.66)


@shot("migfer", 27.02, "studio", "warm", (0, (.6, 2.7, 8.4), (0, 2.75, -1), 50, 2), (1, (.1, 2.5, 9.2), (0, 2.95, -1), 50, 0), shadow=((0, 0, 0), 12))
def s14(m, t, T):
    lineup(m, T, 27.66)


@shot("ressam", 28.22, "studio", "warm", (0, (1.9, 2.8, 5.6), (.42, 2.6, -.7), 43, -2), (1, (1.5, 2.75, 4.9), (.45, 2.65, -.7), 43, 1), shadow=((0, 0, 0), 12))
def s15(m, t, T):
    m.bare = ("Ressam",)
    # panel of tank skin with a star in progress
    c = V(-.62, 2.35, -.55)
    A = rot(.42)
    puff(m, c, (2.3, 2.5, .34), "#6f8a43", RUB, A, .35, .045)
    f = ease(28.22, 28.95, T)
    for i in range(5):
        if f * 5 > i:
            a = 2 * pi * i / 5
            q = [V(.75 * sin(a) * g, .75 * cos(a) * g, .19) for g in (0, min(1, f * 5 - i))]
            b1, b2 = V(.29 * sin(a + pi / 5), .29 * cos(a + pi / 5), .19), V(.29 * sin(a - pi / 5), .29 * cos(a - pi / 5), .19)
            g = np.array([[c + A @ q[0], c + A @ b2], [c + A @ b1, c + A @ q[1]]])
            m.add(g, MAT, rgb("#f7f3e2"), n=np.broadcast_to(A[:, 2], g.shape))
    a = 2 * pi * f * .98
    tip = c + A @ V(.62 * sin(a), .62 * cos(a), .24)
    p = V(1.05, 0, .05)
    hand = tip + V(.30, -.10, .38)
    rod(m, hand + V(.13, -.06, .16), tip, .028, "#d59a4e", WOOD, .014, 7)
    ball(m, tip, (.06, .06, .08), "#fff7e0", MAT, ink=.015, n=9, r=7)
    pal = p + V(.35, 1.95, .80)
    turned(m, pal, [.001, .38, .38, .001], [0, 0, .05, .05], "#b9864a", WOOD, tilt(.9), .025, 21, .8)
    for i, col in enumerate(("#e2463f", "#ffd24d", "#3a86d8", "#fffdf6", "#4f8433")):
        ball(m, pal + tilt(.9) @ V(.24 * cos(i * 1.1), .07, .19 * sin(i * 1.1)), (.065, .03, .065), col, RUB, tilt(.9), .012, 9, 7)
    stand(m, T, ressam, p, -.40, "smile" if T < 28.8 else "wink", [hand, pal + V(.05, -.08, .05)], turn=lerp(-.5, .35, ease(28.7, 28.92, T)), bank=.05 * sin(T * 6))


@shot("dekorcu", 29.16, "studio", "warm", (0, (2.2, 2.0, 8.6), (.1, 3.0, -1.5), 50, 2), (1, (.8, 2.5, 7.6), (0, 2.95, -1.5), 50, 0), shadow=((0, 0, 0), 12), sd=0.15)
def s16(m, t, T):
    m.bare = ("Dekorcu",)
    d = ease(29.55, 29.95, T)
    d = d + hop(T, 29.95, .3, .035)
    top, H_ = 6.6, 5.4
    low = top - .25 - H_ * d
    puff(m, V(-.35, top + .1, -2.9), (6.2, .22, .22), "#8a5f38", WOOD, e=.4)
    n = 9
    y = np.linspace(low, top, n)
    q = np.stack([np.stack((np.array([-3.35, 2.65]), 0 * np.arange(2) + yy, 0 * np.arange(2) - 2.9 + .05 * sin(yy * 3 + T * 9)), 1) for yy in y])
    uv = np.stack([np.stack((np.array([0, 1.]), 0 * np.arange(2) + 1 - (top - yy) / H_, 0 * np.arange(2)), 1) for yy in y])
    m.add(q, DECAL, 7.0, n=np.broadcast_to(V(0, 0, 1), q.shape), uv=uv)
    rod(m, V(-3.35, low, -2.88), V(2.65, low, -2.88), .16 - .06 * sat(d), "#d9c49a", WOOD, .04)
    p = V(1.55, 0, -.5)
    pull = ease(29.3, 29.6, T)
    g = p + V(.62, 3.45 - 1.9 * pull, .25)
    tube(m, [V(p[0] + .62, 7.4, -.6), g, g + V(.05, -1.0, .1), g + V(.3, -g[1] + .05, .3)], .038, "#e2c27a", WOOD, .02, 7)
    stand(m, T, dekor, p, -.22, "grit" if T < 29.7 else "smile", [lerp(g - V(.1, .25, 0), p + V(-.95, 2.55, .3), ease(29.95, 30.2, T)), g], bob=-.22 * pulse(T, 29.3, 29.8), lean=.12 * pull, turn=lerp(-.1, .12, ease(29.9, 30.1, T)))


def gramophone(m, p, T, s=1.0, yaw=0):
    A = rot(yaw)

    def w(x, y, z):
        return p + A @ (s * V(x, y, z))
    puff(m, w(0, .26, 0), s * V(1.35, .5, 1.25), "#8b4a2c", WOOD, A, .12, .035)
    turned(m, w(0, .52, 0), s * np.array([.001, .60, .60, .001]), s * np.array([0, 0, .06, .06]), "#1c1920", MAT, A, .02, 29)
    disc(m, w(0, .592, 0), .585 * s, 12, A @ tilt(-pi / 2) @ roll(-T * 5.5))
    B = A @ rot(-.12) @ tilt(.95)
    base = w(-.42, .75, -.45)
    tube(m, [w(-.50, .5, -.5), w(-.50, .95, -.55), base + B @ V(0, .3 * s, 0)], .055 * s, "#d8a93a", METAL, .02)
    turned(m, base + B @ V(0, .15, 0), s * np.array([.06, .10, .20, .42, .72, .78, .70, .30, .05]), s * np.array([0, .4, .75, 1.05, 1.25, 1.27, 1.22, .9, .4]), "#e2b13c", METAL, B, .03, 25)
    rod(m, w(.50, .62, -.45), w(.24, .66, .12), .025 * s, "#cfd4d9", METAL, .012, 7)
    return base + B @ V(0, 1.25 * s, 0), B @ tilt(-pi / 2)


@shot("sesmuh", 30.60, "studio", "warm", (0, (-1.0, 3.5, 8.0), (0, 2.45, -.5), 47, -2), (1, (.5, 3.1, 7.0), (0, 2.5, -.5), 47, 1), shadow=((0, 0, 0), 12))
def s17(m, t, T):
    m.bare = ("Sesci",)
    puff(m, V(-.95, .62, -.1), (1.7, 1.24, 1.5), "#a5764a", WOOD, e=.1, ink=.045)
    c, B = gramophone(m, V(-.95, 1.24, -.1), T, 1.0, .25)
    waves(m, c, B, T, 4, 1.7, 1.7, r0=.45, r1=.9)
    p = V(1.05, 0, -.7)
    beat = abs(sin(T * 7.2))
    stand(m, T, sesci, p, -.15, "smile" if T > 31.5 else "deadpan", [p + V(-.62, 2.86, .12), p + V(.75, 2.0 + .22 * beat, .55)], nod=.20 * beat - .05, turn=-.25 + .1 * sin(T * 3.6), bob=-.05 * beat)


# ================================================================= 6. The Ghost Army
@shot("amblem", 32.46, "night", "moon", (0, (-1.7, 1.5, 10.8), (0, 3.6, 0), 52, -3), (1, (.7, 2.2, 8.2), (0, 3.75, 0), 50, 1), shadow=((0, 0, 0), 16), sd=0.15)
def s18(m, t, T):
    r = ease(32.5, 33.35, T)
    y = 1.4 + 3.5 * r + hop(T, 33.35, .4, .10)
    for x in (-1.95, 1.95):
        rod(m, V(x, 0, -1), V(x, 7.0, -1), .09, "#8a5f38", WOOD, .04)
    quad_y = V(0, y, -.98)
    n = 13
    xs = np.linspace(-1.75, 1.75, n)
    wav = .10 * np.sin(xs * 2.4 + T * 5)
    q = np.stack([np.stack((xs, 0 * xs + y + j * 1.72, wav - .95), 1) for j in (-1, 1)])
    uv = np.stack([np.stack(((xs + 1.75) / 3.5, 0 * xs + (j + 1) / 2, 0 * xs), 1) for j in (-1, 1)])
    m.add(q, DECAL, 1.0, n=np.broadcast_to(V(0, 0, 1), q.shape), uv=uv)
    rod(m, V(-1.95, y + 1.76, -.95), V(1.95, y + 1.76, -.95), .07, "#8a5f38", WOOD, .035)
    rod(m, V(-1.8, y - 1.74, -.92), V(1.8, y - 1.74, -.92), .055, "#8a5f38", WOOD, .03)
    m.uniforms.update(flash=.16 * ease(32.5, 33.2, T), burst=(0, 3.6, 2.8))
    for i, (s, x) in enumerate(((dekor, -1.80), (kaptan, -.62), (ressam, .62), (sesci, 1.80))):
        p = V(x, 0, 1.3 + .2 * abs(x))
        a = ease(33.5 + .08 * i, 33.8 + .08 * i, T)
        stand(m, T + i, s, p, pi if T < 0 else .0, "deadpan" if i != 2 else "smile", [p + V(-.5, 1.4, .1), lerp(p + V(.55, 1.4, .1), p + V(.60, 3.02, .42), a)], .72, nod=-.05)


@shot("binyuz", 34.86, "parade", "front", (0, (.3, 2.6, 5.4), (0, 2.45, -.6), 46, 0), (.35, (.3, 2.9, 6.6), (0, 2.4, -1.5), 48, 0), (1, (3.4, 12.4, 13.5), (0, 1.0, -8.5), 50, 3), shadow=((0, 0, -10), 24))
def s19(m, t, T):
    p = V(0, 0, 0)
    c = p + V(0, 1.52 + .03 * sin(T * 6), .85)
    decal(m, c, 1.75, 1.45, 11, tilt(-.05), "#8a5f38", .08)
    stand(m, T, ressam, p, 0, "laugh" if T > 35.5 else "smile", [c + V(-.86, -.1, 0), c + V(.86, -.1, 0)], nod=.05)


@shot("gizli", 37.18, "night", "moon", (0, (4.5, 1.2, 7.0), (-.4, 2.1, -2.0), 56, 2), (1, (3.9, 1.7, 8.6), (-.1, 2.2, .6), 54, -1), shadow=((0, 0, 0), 18), sd=0.18)
def s20(m, t, T):
    # tiptoe with a rolled up tank on a pole
    stride, cad = .62, 2.1
    z0 = -5.2
    stop = 39.05
    clock = min(T, stop) - 37.18
    A = eye3
    pos = []
    for i, (s, dz) in enumerate(((kaptan, 3.0), (ressam, .6), (dekor, -3.2), (sesci, -5.4))):
        x = -.25 * (i % 2)
        ph = clock * cad
        o = V(x, 0, z0 + dz + ph * stride)
        feet = steps(ph, lambda j, d: V(x + .17 * d, 0, z0 + dz + (j + .5) * stride))
        hush = ease(39.05, 39.25, T) if i == 0 else 0
        pole = o + V(.42, 2.42, 0)
        g = [o + V(-.42, 2.05, .55), o + V(.42, 2.05, .55)]
        if i in (1, 2):
            g = [o + V(-.45, 1.7, .35), pole + V(0, .02, .25)]
        if i == 0:
            g = [o + V(-.55, 1.5 + .5 * hush, .3), lerp(o + V(.42, 2.05, .55), o + V(.03, 2.62, .74), hush)]
        crouch = -.30 - .05 * sin(ph * pi) ** 2
        stand(m, T + i, s, o, 0, "deadpan" if hush > .5 else ("grit", "deadpan", "grit", "surprised")[i], g, feet=feet, bob=crouch, lean=.20, nod=-.12, turn=.45 * sin(T * 2.4 + i * 2) * (1 - hush), id=s.name)
        pos.append(pole)
    a, b = pos[1] + V(0, 0, .8), pos[2] - V(0, 0, .8)
    rod(m, a, b, .07, "#8a5f38", WOOD, .03)
    c = (a + b) / 2 - up * .52
    turned(m, c - V(0, 0, 1.25), [.001, .50, .54, .54, .50, .001], [0, 0, .1, 2.4, 2.5, 2.5], "#6f8a43", RUB, tilt(pi / 2), .045, 21)
    for z in (-.7, .7):
        ring(m, c + V(0, 0, z), .57, .045, "#d9b26a", eye3, WOOD, 25)
        rod(m, c + V(0, .5, z), c + V(0, .56, z), .05, "#d9b26a", WOOD, .02)
    goose(m, V(1.55, 0, z0 + 4.3 + clock * cad * stride), .0, T, 1.0, look=.4 * sin(T * 3))
    # the front line flickers beyond the trees
    fl = max(0, sin(T * 9.1) * sin(T * 3.7)) ** 3
    m.uniforms.update(flash=.35 * fl, burst=(-12, 6, -38))


# ================================================================= 7. By day
@shot("tarla", 40.44, "empty", "front", (0, (-3.4, 2.6, 7.5), (0, 1.8, -8), 55, -2), (1, (-1.6, 9.6, 10.5), (0, 0, -15), 55, 1), shadow=((0, 0, -16), 30))
def s21(m, t, T):
    r = np.random.default_rng(3)
    k = 0
    for j in range(5):
        for i in range(-2, 3):
            k += 1
            p = V(i * 6.9 + 1.2 * (j % 2), 0, -6 - j * 9.5 + r.uniform(-.5, .5))
            at = 40.50 + .30 * j + .07 * ((i * 7 + j * 3) % 5)
            u = ease(at, at + .24, T)
            air = max(.05, u + hop(T, at + .24, .28, .12))
            MINI.put(m, p, rot(r.uniform(-.15, .15)), .92, warp=soft(T, min(1.1, air)))
    p = V(-1.9, 0, 1.4)
    v = abs(sin(T * 9))
    g = p + V(0, 1.55 - .5 * v, .6)
    rod(m, p + V(0, .02, .6), p + V(0, .85, .6), .11, "#d8453a", METAL, .03)
    rod(m, p + V(0, .8, .6), g, .035, "#aab4bd", METAL, .015)
    rod(m, g - V(.36, 0, 0), g + V(.36, 0, 0), .05, "#8a5f38", WOOD, .025)
    stand(m, T, dekor, p, .3, "grit", [g - V(.3, 0, 0), g + V(.3, 0, 0)], bob=-.10 - .28 * v, lean=.18 + .2 * v)


@shot("ucak", 42.72, "empty", "front", (0, (4.6, 2.0, 9.2), (.2, 1.9, .4), 52, 2), (1, (2.3, 1.9, 8.4), (0, 1.9, .8), 50, -1), shadow=((0, 0, 0), 15))
def s22(m, t, T):
    c = V(-.2, 1.75, -1.6)
    DUMMY.put(m, c, rot(.12) @ tilt(-.10), warp=lambda q: q + np.stack((0 * q[:, 0], .10 * np.sin(T * 7 + q[:, 0]) * (q[:, 0] / 4.6) ** 2, 0 * q[:, 0]), 1))
    for d in (-1, 1):
        rod(m, c + V(d * 1.3, -.2, .9), c + V(d * 1.45, -1.3, 1.0), .07, "#aab4bd", METAL)
        turned(m, c + V(d * 1.45 - .12, -1.42, 1.0), [.001, .33, .33, .001], [0, 0, .22, .22], "#2c262b", RUB, roll(-pi / 2), .035, 19)
    nose = c + rot(.12) @ tilt(-.10) @ V(0, 0, 2.75)
    fall = T - 43.92
    p = V(1.75, 0, 1.5)
    if fall < 0:
        propeller(m, nose, T * 5 if T < 43.7 else 2.0, rot(.12))
        g = nose + V(.32, .1, .25)
        stand(m, T, sesci, p, -.6, "deadpan", [g, p + V(.55, 1.4, .2)], turn=-.2, lean=.08)
    else:
        y = max(.12, nose[1] - 6 * fall * fall)
        q = V(nose[0] + .1, y, nose[2] + .5 * min(fall, .6))
        propeller(m, q, 2.0 + 2 * min(fall, .6), rot(.12) @ tilt(-1.45 * ease(0, .55, fall)))
        dust(m, V(q[0], .1, q[2]), fall - .55, .9)
        stand(m, T, sesci, p, -.6, "surprised" if fall < .45 else "deadpan", [nose + V(.32, .1, .25), p + V(.55, 1.4, .2)], turn=lerp(-.2, .55, ease(.35, .55, fall)), nod=.35 * pulse(fall, 0, .5))


@shot("ortu", 44.78, "army", "front", (0, (10.4, 5.4, 7.6), (.6, 1.8, -.7), 50, -1), (1, (9.8, 4.4, 8.6), (.7, 1.9, -.3), 48, 1), shadow=((0, 0, 0), 15))
def s23(m, t, T):
    BALLOON.put(m, V(0, 0, 0), rot(.35), warp=soft(T, 1, .012))
    u = ease(44.85, 45.5, T)
    back = ease(46.35, 46.75, T)
    A = rot(.35)
    z1 = lerp(-4.4, -.1, u) - .9 * back
    lift_ = 1.3 * pulse(T, 44.85, 45.5)
    n = 15
    us, vs = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, n))
    x = us * 2.55
    z = -4.5 + (z1 + 4.5) * vs
    prof = np.where(abs(us) < .55, 3.72, np.where(abs(us) < .72, 2.75, 1.15)) - .55 * np.clip((-z - 1.6) / 2, 0, 1)
    y = prof + .06 * np.sin(8 * us + 5 * vs + 3 * T) + lift_ * vs ** 2
    q = np.stack((x, y, z), 2) @ A.T
    m.add(q, CAMO, rgb("#8fa25c"), uv=np.stack((us * 2 + 2, 0 * us, vs * 3), 2), closed=False)
    edge = np.concatenate((q[-1], q[::-1, -1][1:], q[0, ::-1][1:], q[:, 0][1:]))
    tube(m, edge, .03, "#24151f", MAT, 0, 6)
    for i, (s, d) in enumerate(((dekor, -1), (ressam, 1))):
        corner = q[-1, 0 if d < 0 else -1]
        def path(q, d=d):
            z = lerp(-4.4, -.1, ease(44.85, 45.5, q)) - .9 * ease(46.35, 46.75, q)
            return A @ V(d * 3.25, 0, max(-1.0, z + .35) + .5)
        p = path(T)
        ok = ease(46.8, 47.05, T) if i else 0
        g = [corner + V(0, .05, 0), p + V(.5, 1.5, .3)] if d > 0 else [p + V(-.5, 1.5, .3), corner + V(0, .05, 0)]
        if i:
            g[1] = lerp(g[1], p + V(.75, 2.75, .4), ok)
        glide(m, T, s, path, ((45.25, 45.5, 2), (46.35, 46.75, 2)), "grit" if T < 45.5 else ("deadpan", "wink")[i], g, twist=lambda q, d=d: .3 if d > 0 else .6, turn=lerp(-.7 * d, .25 if i else .1, ease(46.75, 47, T)), lean=.10 * u)


@shot("kesif", 47.32, "army", "front", (0, (5.2, 20.6, 8.6), (-2.6, 16.6, -.5), 56, 7), (1, (6.4, 19.8, 3.6), (.6, 16.4, -4.5), 54, -4), shadow=((0, 0, -20), 34), sd=.2)
def s24(m, t, T):
    u = (T - 47.32) / 1.8
    p = V(-5.5 + 6.5 * u, 16.6 + .3 * sin(T * 3), 1.5 - 5.5 * u)
    R = rot(2.35) @ roll(-.30 + .12 * sin(T * 2.5)) @ tilt(.06)
    RECON.put(m, p, R, 1.0)
    propeller(m, p + R @ V(0, 0, 2.76), T * 46, R)
    # pilot leans out, delighted
    P = p + R @ V(.05, .10, .10)
    F = rot(.95) @ roll(-.22) @ tilt(.20)
    c = P + F @ V(.0, .70, .85)
    puff(m, c, (.42, .34, .36), "#2a2529", METAL, F, .2, .025)
    turned(m, c, [.001, .13, .13, .001], [0, 0, .32, .32], "#4a434b", METAL, F @ tilt(pi / 2), .02, 17)
    bust(m, T, pilot, P, F, F @ tilt(.12), "laugh" if T > 48.25 else "surprised", [c + F @ V(-.24, 0, 0), c + F @ V(.24, 0, 0)], .85)


@shot("vizor", 49.14, "army", "front", (0, (.8, 43, -14.0), (0, 0, -22.5), 50, 9), (.4, (.2, 37, -16.5), (0, 0, -23.0), 50, 3), (1, (0, 35.5, -17.0), (0, 0, -23.0), 50, 2), shadow=((0, 0, -22), 34))
def s25(m, t, T):
    for i, (x, z) in enumerate(((-3.4, -13), (3.6, -24), (-3.6, -35))):
        p = V(x, 0, z)
        stand(m, T + i, asker, p, .6 * i, "laugh", [p + V(-.7, 2.9 + .3 * sin(T * 12 + i), .3), p + V(.7, 2.9 - .3 * sin(T * 12 + i), .3)], id=f"el{i}")


# ================================================================= 8. By night
@shot("kamyon", 50.96, "night", "moon", (0, (-3.4, 1.1, 10.0), (.3, 2.5, -3.5), 54, -3), (1, (-3.0, 1.6, 9.0), (-.75, 2.9, 0), 53, 1), shadow=((0, 0, 0), 18))
def s26(m, t, T):
    u = ease(50.7, 53.0, T)
    c = V(.5, .03 * sin(T * 24) * (1 - u), -9.5 + 10.2 * u)
    R = rot(-.22 + .1 * (1 - u))
    SPKTRUCK.put(m, c, R)
    speakers(m, c, R, 0, 0)
    m.uniforms.update(flash=.20, burst=tuple(c + R @ V(0, 1.6, 4.6)))
    p = V(-2.35, 0, 3.2)
    b = sin(T * 7)
    m.bare = ()
    stand(m, T, sesci, p, .35, "deadpan", [p + V(-.55, 2.2 + .35 * b, .5), p + V(.62, 2.6 + .35 * b, .45)], turn=.5)


@shot("hoparlor", 53.30, "night", "moon", (0, (1.6, 3.3, 7.8), (.55, 3.0, -1.5), 50, 2), (.3, (1.1, 3.1, 7.3), (.55, 3.1, -1.5), 50, 0), (1, (-.3, 3.2, 8.8), (.45, 3.2, -1.5), 54, -2), shadow=((0, 0, 0), 14))
def s27(m, t, T):
    on = ease(53.5, 53.7, T)
    SPKTRUCK.put(m, V(0, 0, -3.2 + .015 * sin(T * 40) * on), rot(pi))
    speakers(m, V(0, 0, -3.2), rot(pi), T, 1.6 * on)
    m.uniforms.update(flash=.22 * on, burst=(0, 3.2, 1.2))
    if on > 0:
        for y, x, s in ((3.98, 0, 1.0), (2.45, 0, .8)):
            for j in range(4):
                u = ((T - 53.55) * 1.25 + j / 4) % 1
                if T - 53.55 > u / 1.25:
                    ring(m, V(x, y, -.5 + 7.5 * u), s * (.8 + 2.2 * u), .024 * (1 - u) + .004, "#fff3b8")
    p = V(1.9, 0, 1.0)
    stand(m, T, sesci, p, -.5, "smile" if on > .5 else "deadpan", [lerp(p + V(-.45, 1.9, .5), p + V(-.45, 1.55, .5), on), p + V(.62, 2.75, .1)], turn=.15, nod=.16 * abs(sin(T * 7)) * on)
    puff(m, p + V(-.55, 1.35, .62), (.5, .34, .3), "#4b5c3c", METAL, e=.15, ink=.03)
    a = lerp(-.7, .7, on)
    rod(m, p + V(-.55, 1.5, .62), p + V(-.55 + .22 * sin(a), 1.5 + .26 * cos(a), .62), .03, "#d8453a", RUB, .015, 7)


@shot("uzak", 55.48, "night", "moon", (0, (1.4, 3.9, 6.0), (.4, 2.8, -10), 58, 0), (1, (-1.0, 9.0, -25.0), (0, 4.5, -46), 60, -7), shadow=((0, 0, -12), 34), sd=0.14)
def s28(m, t, T):
    for j in range(9):
        z = -2 - 6.5 * ((T * 3.2 + j) % 9)
        k = -z / 58
        ring(m, V(0, 3.6 + 4 * k, z), 2.0 + 7.5 * k, .05, "#fff3b8")


def sentries(m, T, scare):
    a, b = V(-1.25, 0, .15), V(1.15, 0, .15)
    sh = .05 * sin(T * 44) * scare
    turn_ = .75 * sin(T * 3.3) * (1 - scare)
    stand(m, T, nobetci, a, .1, "grit" if scare > .4 else "deadpan", [a + V(-.55, 1.5 + 1.2 * scare, .3), a + V(.45, 1.5 + 1.1 * scare, .4)], turn=.45 * scare + .3 * turn_, bank=sh, bob=-.10 * scare, id="n1")
    stand(m, T + 1.3, nobetci, b, -.1, "surprised" if scare > .25 else "deadpan", [b + V(-.45, 1.55 + 1.15 * scare, .4), b + V(.55, 1.5 + 1.1 * scare, .3)], turn=-.45 * scare, bank=-sh, bob=-.10 * scare, id="n2")


@shot("nobet", 56.42, "post", "moon", (0, (1.9, 2.0, 9.6), (.1, 2.2, .6), 48, 1), (1, (.4, 2.1, 7.7), (0, 2.45, .5), 47, -2), shadow=((0, 0, 0), 14))
def s29(m, t, T):
    sc = ease(56.7, 57.3, T)
    sentries(m, T, sc)
    j = abs(sin(T * 21)) * .12 * sc
    q = V(-.05, 1.42 + j, 2.55)
    rod(m, q, q + up * .30, .15, "#e9e4da", METAL, .025, 13)
    ring(m, q + V(.19, .15, 0), .08, .022, "#e9e4da", eye3, METAL, 15)
    for i in range(4):
        u = (T * 2.2 + i / 4) % 1
        if sc > .4:
            ball(m, q + V(.12 * sin(i * 4) * u, .35 + .5 * u - .7 * u * u, .1 * cos(i * 3) * u), .035, "#7a4a2c", RUB, ink=.01, n=7, r=5)
    for j in range(4):
        u = (T * .9 + j / 4) % 1
        ring(m, V(-9 + 9 * u, 3.6, -8 + 6 * u), 1.0 + 2.6 * u, .026 * sc * (1 - .5 * u) + .002, "#fff3b8", rot(.9))
    m.uniforms.update(flash=.13, burst=(0, 2.6, 3.2))


@shot("plak", 59.00, "night", "moon", (0, (-1.2, 3.1, 8.0), (.05, 2.3, .4), 46, -1), (1, (-.4, 2.8, 7.2), (.05, 2.35, .4), 45, 1), shadow=((0, 0, 0), 14))
def s30(m, t, T):
    SPKTRUCK.put(m, V(1.2, 0, -4.6), rot(1.9))
    speakers(m, V(1.2, 0, -4.6), rot(1.9), T, 1)
    puff(m, V(-.85, .62, .6), (1.7, 1.24, 1.5), "#a5764a", WOOD, e=.1, ink=.045)
    c, B = gramophone(m, V(-.85, 1.24, .6), T, 1.0, .25)
    p = V(1.05, 0, .1)
    sip = pulse(T, 59.25, 60.15)
    cup = lerp(p + V(-.35, 2.0, .62), p + V(-.10, 2.52, .74), sip)
    rod(m, cup - up * .12, cup + up * .14, .12, "#d8453a", METAL, .025, 13)
    for i in range(3):
        m.air.emit(cup + V(.04 * sin(T * 4 + i), .3 + .17 * i, 0), .08 + .05 * i, .28 - .07 * i, 2, i)
    stand(m, T, sesci, p, -.1, "blink" if sip > .5 else "smile", [cup + V(-.05, 0, .08), p + V(.55, 1.45, .2)], nod=-.10 * sip + .08 * sin(T * 7), turn=-.12)
    m.uniforms.update(flash=.17, burst=(0, 3.0, 3.4))


# ================================================================= 9. By radio
def mic(m, g, R=eye3):
    rod(m, g - R @ V(0, .28, 0), g + R @ V(0, .10, 0), .05, "#2a2529", METAL, .02)
    ball(m, g + R @ V(0, .22, 0), (.14, .17, .14), "#b9bec6", METAL, R, .03, 17, 11)


@shot("telsiz", 60.22, "radio", "lamp", (0, (-2.0, 3.3, 6.0), (.1, 2.5, -.6), 47, -2), (1, (-.5, 2.8, 5.0), (.05, 2.55, -.6), 46, 1), shadow=((0, 0, 0), 8))
def s31(m, t, T):
    m.bare = ("Kaptan",)
    p = V(-.35, 0, -.35)
    g = p + V(-.40, 2.08, .75)
    mic(m, g)
    tap = max(0, sin(T * 23)) * (1 if sin(T * 5.1) > -.3 else 0)
    key_ = V(1.05, 1.58, -.45)
    puff(m, key_, (.42, .10, .30), "#2a2529", METAL, e=.2, ink=.02)
    ball(m, key_ + V(0, .13 - .05 * tap, .05), (.08, .04, .08), "#d8453a", RUB, ink=.015, n=11, r=7)
    h, H = stand(m, T, kaptan, p, .12, "talk", [g + V(0, -.2, .02), key_ + V(0, .22 - .05 * tap, .06)], turn=.30 * sin(T * 1.7), nod=.06)
    headphones(m, h, H, .60)
    for i in range(3):
        u = (T * 1.6 + i / 3) % 1
        a = np.linspace(-.8, .8, 13)
        tube(m, V(.55, 4.6, -1.65) + (.25 + .9 * u) * np.stack((np.sin(a), np.cos(a), 0 * a), 1), .022 * (1 - u) + .003, "#fff3b8", GLOW, 0, 5)
    m.uniforms.update(flash=.12, burst=(.15, 4.1, 0.2))


@shot("fisilti", 62.60, "radio", "lamp", (0, (.7, 2.8, 5.0), (.12, 2.65, -.2), 45, 2), (1, (.2, 2.8, 4.1), (.0, 2.7, -.2), 45, -1), shadow=((0, 0, 0), 8))
def s32(m, t, T):
    m.bare = ("Kaptan", "Dekorcu")
    p = V(-.45, 0, -.2)
    g = p + V(.36, 2.12, .80)
    mic(m, g, roll(.35))
    h, H = stand(m, T, kaptan, p, .15, "talk", [p + V(-.42, 2.66, .66), g + V(.08, -.2, .02)], turn=.42 * sin((T - 62.6) * 2.6) * (T < 64.0), nod=.10, lean=.10, bob=-.05)
    headphones(m, h, H, .60)
    # the whole "division": one man, two lids
    q = V(.88, 0, -1.0)
    k = abs(sin(T * 8.5))
    G = [q + V(-.10 - .28 * k, 2.35, .62), q + V(.10 + .28 * k, 2.35, .62)]
    for d, c in zip((-1, 1), G):
        turned(m, c, [.001, .42, .44, .16, .10, .001], [0, 0, .04, .16, .20, .20], "#c9ced4", METAL, roll(-d * pi / 2), .03, 25)
    stand(m, T, dekor, q, -.15, "squint", [G[0] - V(.18, 0, 0), G[1] + V(.18, 0, 0)], bob=.05 * k)
    m.uniforms.update(flash=.12, burst=(.15, 4.1, 0.4))


@shot("not", 64.66, "post", "moon", (0, (-.9, 2.9, 6.0), (.1, 2.7, .4), 44, -2), (.45, (-.5, 2.7, 5.3), (.05, 2.6, .4), 44, 0), (1, (-.1, 2.5, 4.5), (0, 2.42, .6), 43, 1), shadow=((0, 0, 0), 12))
def s33(m, t, T):
    p = V(0, 0, 0)
    u = ease(65.05, 65.35, T)
    c = p + V(0, lerp(1.35, 2.02, u), lerp(.55, .92, u))
    R = tilt(lerp(-1.2, -.05, u)) @ roll(.05 * sin(T * 30) * u)
    decal(m, c, 1.35, 1.35, 8, R, "#8a5f38", .06)
    h, H = stand(m, T, nobetci, p, 0, "surprised" if T < 65.1 else "grit", [c + R @ V(-.68, -.15, 0), c + R @ V(.68, -.15, 0)], nod=.28 * (1 - u), id="n1")
    sweat(m, h, H, T, 4)
    m.uniforms.update(flash=.16, burst=(0, 2.8, 3.0))


# ================================================================= 10. The bait is taken
def hq_lamp(m, T, swing=0.0, gain=.10):
    a = swing * sin(T * 5.2)
    o = V(0, 6.2, .1)
    c = o + V(sin(a) * 1.55, -cos(a) * 1.55, 0)
    rod(m, o, c, .018, "#2a2529", ink=.01, n=6)
    lamp(m, c + up * -.1, s=1.25)
    m.uniforms.update(flash=gain, burst=tuple(c + V(0, -.5, .4)))


@shot("karargah", 66.36, "hq", "room", (0, (-1.6, 3.6, 8.4), (0, 2.9, -1.2), 47, -1), (1, (-.3, 3.3, 6.8), (0, 2.85, -1.2), 46, 0), shadow=((0, 0, 0), 9), sd=0.18)
def s34(m, t, T):
    hq_lamp(m, T)
    a, b = V(-1.15, 0, -1.9), V(1.15, 0, -1.9)
    stand(m, T, general, a, .08, "deadpan", [a + V(-.45, 1.78, .95), a + V(.40, 1.78, 1.0)], lean=.16, nod=.18, turn=.2)
    stand(m, T, subay, b, -.08, "deadpan", [b + V(-.40, 1.78, 1.0), b + V(.45, 1.78, .95)], lean=.14, nod=.16, turn=-.25)


@shot("foto", 67.52, "hq", "room", (0, (.1, 5.5, 3.0), (-.45, 1.66, .15), 48, 4), (1, (.1, 4.7, 2.2), (.1, 1.66, .10), 46, -3), shadow=((0, 0, 0), 9))
def s35(m, t, T):
    hq_lamp(m, T, 0, .07)
    for i, (at, x, z, a) in enumerate(((67.62, -.95, -.15, .22), (68.02, .95, .05, -.16), (68.45, -.05, .35, .05))):
        u = ease(at - .16, at, T)
        if u > 0:
            c = V(lerp(x * 2.4, x, u), 1.70 + .012 * i + 1.3 * (1 - u), lerp(z - 1.6, z, u))
            decal(m, c, 1.5, 1.5, 2, rot(a + 1.2 * (1 - u)) @ tilt(-pi / 2), "#f6f1e2", .015)
    gl = ease(68.6, 68.85, T)
    if gl > 0:
        c = V(lerp(2.4, .25 + .30 * sin((T - 68.6) * 3.2), gl), 2.35, lerp(1.6, .30 + .12 * cos((T - 68.6) * 3), gl))
        R = tilt(-pi / 2 + .35)
        ring(m, c, .46, .05, "#d9a62b", R, METAL, 37)
        rod(m, c + R @ V(.33, -.33, 0), c + R @ V(.85, -.85, 0), .06, "#6d4429", WOOD, .025)
        stand(m, T, general, V(1.6, -.1, 2.6), pi + .55, "deadpan", [V(1.9, 1.4, 1.6), c + R @ V(.80, -.80, 0)], nod=.3)


@shot("kulak", 69.60, "hq", "room", (0, (.9, 3.2, 4.6), (-.05, 2.9, -1.4), 43, 2), (.75, (.35, 3.1, 3.7), (-.05, 2.95, -1.4), 43, 0), (1, (.2, 3.1, 3.2), (-.05, 2.95, -1.4), 43, -1), shadow=((0, 0, 0), 9))
def s36(m, t, T):
    hear = ease(69.95, 70.25, T)
    pop = 71.70
    hq_lamp(m, T, .16 * hear, .09)
    j = .018 * sin(T * 46) * hear
    a, b = V(-.62, 0, -1.9), V(1.35, 0, -2.4)
    m.monocle_off = T > pop
    mood = "deadpan" if T < 70.2 else "surprised" if T > pop - .05 else "sad"
    h, H = stand(m, T, general, a, .06, mood, [a + V(-.5, 1.78, .95), lerp(a + V(.40, 1.78, 1.0), a + V(.78, 2.92, .16), hear * (1 - ease(71.6, 71.75, T)))], turn=-.35 * hear * (1 - ease(71.5, 71.7, T)), bank=.10 * hear + j)
    stand(m, T, subay, b, -.2, "grit" if hear > .5 else "deadpan", [b + V(-.4, 1.9 + .8 * hear, .7), b + V(.45, 1.9 + .8 * hear, .6)], turn=.3 * sin(T * 5) * hear, bank=-j)
    if T > pop:
        u = T - pop
        q = h + V(.158 + .5 * u, -.02 + 2.2 * u - 5.5 * u * u, .55 + 1.6 * u)
        ring(m, q, .112, .016, "#d9a62b", rot(u * 14) @ tilt(u * 9), METAL, 25)
    for i in range(9):
        u = (T * .8 + i * .37) % 1
        if hear > .3:
            m.air.emit(V(-1.8 + .45 * i, 5.4 - 3.4 * u, -1.0 + .3 * sin(i * 3)), .03, .7 * (1 - u), 1, i * .1)


@shot("harita", 72.24, "hq", "room", (0, (.9, 4.3, 3.6), (.55, 1.66, -.3), 48, 3), (1, (-1.0, 4.5, 3.4), (-.55, 1.66, .55), 48, -2), shadow=((0, 0, 0), 9))
def s37(m, t, T):
    hq_lamp(m, T, .05, .07)
    u = ease(72.55, 73.75, T)
    a, b = V(1.35, 1.68, -.62), V(-1.05, 1.68, .95)
    c = lerp(a, b, u)
    yaw = np.arctan2((b - a)[0], (b - a)[2])
    for i, (x, z) in enumerate(((0, .35), (-.42, -.25), (.42, -.25))):
        MINIGREY.put(m, c + rot(yaw) @ V(x, 0, z), rot(yaw), .098)
    n = max(2, int(24 * u))
    if u > .03:
        for i in range(0, n - 1, 2):
            s0, s1 = i / 24, min(u, (i + 1) / 24)
            rod(m, lerp(a, b, s0) + up * .01, lerp(a, b, s1) + up * .01, .035, "#d3302b", MAT, 0, 6)
    stick = c + rot(yaw) @ V(0, .12, -.62)
    d = rot(yaw)
    puff(m, stick, (.95, .10, .10), "#8a5f38", WOOD, d, .3, .02)
    grip = stick + V(.95, .75, -1.15)
    rod(m, stick, grip, .035, "#8a5f38", WOOD, .018, 8)
    def path(q):
        return V(1.5 - 1.6 * ease(72.55, 73.75, q), 0, -2.35)
    p = path(T)
    glide(m, T, general, path, ((72.6, 73.7, 6),), "determined", [p + V(-.45, 1.8, .8), grip], twist=lambda q: .05, nod=.35, lean=.24)


@shot("sevk", 74.02, "bridge", "back", (0, (6.6, 1.6, -21), (1.0, 2.2, -14), 52, 2), (1, (6.9, 2.1, -23.2), (.4, 2.0, -17.5), 54, -1), shadow=((0, 0, -16), 24))
def s38(m, t, T):
    for i in range(3):
        z = -9 - 5.4 * t + i * 10.5
        c = V(0, .04 * abs(sin(T * 19 + i)), z - 4)
        if z < 12:
            GREY.put(m, c + V(0, .10 if z > -11 else 0, 0), rot(pi) @ tilt(.012 * sin(T * 23 + i)))
            for d in (-1, 1):
                dust(m, c + V(d * 1.8, .1, 3.8), (T * 1.5 + i * .3 + d * .2) % 1, 1.4)
    for i in range(3):
        march(m, T - 74.02 + .3, nobetci, V(3.25, 0, -13.0 - i * 1.9), pi, .72, 2.9, mood="determined", id=f"y{i}")


def barrier(m, a):
    h = V(-3.6, 1.15, -11)
    rod(m, h - up * 1.15, h + up * .15, .13, "#59636f", METAL, .04)
    R = roll(a)
    for i in range(9):
        rod(m, h + R @ V(.72 * i, 0, .1), h + R @ V(.72 * (i + 1), 0, .1), .075, "#d9473d" if i % 2 else "#f5efe0", WOOD, .03, 9)
    puff(m, h + R @ V(-.45, 0, .1), (.6, .5, .4), "#59636f", METAL, R, .2)


@shot("kopru", 75.54, "bridge", "front", (0, (-1.4, 2.4, .8), (1.8, 2.0, -11), 56, -1), (.45, (-.6, 2.1, -1.0), (3.4, 1.9, -11), 49, 0), (1, (1.7, 1.9, -4.4), (5.1, 1.6, -11), 43, 1), shadow=((0, 0, -6), 24))
def s39(m, t, T):
    barrier(m, 1.05 + .12 * sin(T * 2.4))
    goose(m, V(4.6, .02, -10.9), -.35, T, 1.35, look=.55 * sin(T * 1.9), beak=.12 * pulse(T, 77.4, 77.9))
    # the sentry's helmet stayed behind
    q = V(4.6, .02, -10.9)
    H = rot(-.35 + .55 * sin(T * 1.9))
    turned(m, q + 1.35 * V(.02 * sin(T * 3), 1.62 + .02 * sin(T * 5), .44) + H @ V(0, -.02, -.02), .45 * np.array([.60, .655, .60, .57, .53, .40, .22, .001]), .45 * np.array([-.02, .02, .16, .30, .44, .575, .64, .66]), "#56626c", METAL, H @ tilt(-.1), .025, 25)
    for i in range(4):
        u = ((T - 75.5) * .33 + i * .29) % 1
        p = V(-4 + 11 * u, .3 + .5 * abs(sin(u * 9 + i)), -8.4 + i * 1.1)
        puff(m, p, (.26, .03, .18), "#c98a3a", LEAF, rot(u * 20) @ tilt(u * 25), .9, .012, 11, 7)


@shot("gecis", 78.44, "bridge", "back", (0, (4.6, 1.5, -8.8), (.2, 2.2, 5), 54, 2), (1, (5.0, 2.2, -11.6), (.2, 2.2, 0), 54, -1), shadow=((0, 0, 0), 24))
def s40(m, t, T):
    barrier(m, 1.25)
    for i in range(3):
        z = 6.5 - 3.6 * t + i * 9.6
        STEEL.put(m, V(-.35, .09 + .02 * abs(sin(T * 21 + i)), z), rot(pi) @ tilt(.010 * sin(T * 20 + i)), .92)
    goose(m, V(4.6, 0, -9.6) if False else V(3.9, 0, -10.6), 2.6, T, 1.3, flap=.6 * abs(sin(T * 9)), look=.2)
    p = V(-2.35, .09, -7.2)
    for i in range(3):
        march(m, t + .4, asker, V(2.25, .09, 1.4 + i * 1.9), pi, .66, 2.6, mood="smile" if i == 0 else "deadpan", id=f"a{i}")


# ================================================================= 11. The tally
@shot("cetele", 80.08, "studio", "warm", (0, (-.6, 3.0, 6.6), (.1, 2.9, -2.6), 50, -2), (1, (.7, 3.0, 7.6), (.1, 3.0, -2.6), 50, 1), shadow=((0, 0, 0), 12))
def s41(m, t, T):
    m.bare = ("Ressam",)
    c = V(0, 3.75, -3.3)
    puff(m, c, (4.5, 3.6, .18), "#5a3d2b", WOOD, e=.05, ink=.05)
    n = 23 * ease(80.1, 82.2, T)
    tip = None
    for i in range(int(np.ceil(n))):
        g, k = divmod(i, 5)
        x0, y0 = c[0] - 1.75 + 1.25 * (g % 3), c[1] + .95 - 1.55 * (g // 3)
        u = min(1, n - i)
        jx = .03 * sin(i * 5)
        if k < 4:
            a, b = V(x0 + .22 * k + jx, y0 + .48, c[2] + .12), V(x0 + .22 * k - jx, y0 - .48, c[2] + .12)
        else:
            a, b = V(x0 - .16, y0 - .30, c[2] + .14), V(x0 + .84, y0 + .30, c[2] + .14)
        e = lerp(a, b, u)
        rod(m, a, e, .042, "#fff6e2", MAT, .0, 7)
        tip = e
    def path(q):
        return V(1.55 - .3 * ease(81.95, 82.4, q), 0, -1.75)

    def twist(q):
        return lerp(-2.5, -.25, ease(82.05, 82.4, q))
    p = path(T)
    aim = (tip if tip is not None else c) + V(0, 0, .06)
    done = ease(82.1, 82.4, T)
    # the chalk sits on a pointer, so the arm keeps its length
    hand = lerp(p + V(-.62, 2.05, -.55) + .22 * (aim - p - V(-.62, 2.05, -.55)), p + V(-.80, 2.30, .5), done)
    aim = lerp(aim, p + V(-1.35, 3.75, .3), done)
    rod(m, hand - .22 * unit(aim - hand), aim, .034, "#d59a4e", WOOD, .015, 7)
    ball(m, aim, (.07, .07, .09), "#fff6e2", MAT, ink=.015, n=9, r=7)
    glide(m, T, ressam, path, ((81.95, 82.4, 4),), "wink" if done > .5 else "determined", [hand, p + V(.55, 1.4, .3)] if done > .5 else [hand, p + V(.6, 1.5, -.2)], twist=twist, turn=lerp(0, .1, done))


@shot("igneler", 82.62, "studio", "warm", (0, (.9, 3.1, 4.4), (.1, 3.2, -2.6), 47, 2), (1, (-.3, 3.1, 5.2), (0, 3.1, -2.6), 48, -1), shadow=((0, 0, 0), 12))
def s42(m, t, T):
    c = V(0, 3.2, -2.7)
    decal(m, c, 4.6, 4.6, 14, eye3, "#6d4429", .12)
    r = np.random.default_rng(21)
    P = []
    for i in range(21):
        a = i * 2.39996
        P.append(c + V(1.55 * np.sqrt((i + .5) / 21) * cos(a) + .1, 1.60 * np.sqrt((i + .5) / 21) * sin(a), .10))
    order = r.permutation(21)
    last = None
    for j, i in enumerate(order):
        at = 82.66 + .055 * j
        u = ease(at, at + .10, T) + hop(T, at + .10, .16, .25) if T > at else 0
        if T <= at:
            continue
        q = P[i] + V(0, 0, .9 * (1 - ease(at, at + .10, T)))
        disc(m, q + V(0, 0, .03), .31 * max(.1, u), 1, eye3, 25)
        ring(m, q + V(0, 0, .03), .31 * max(.1, u), .018, "#24151f", eye3, MAT, 25)
        if last is not None:
            tube(m, [last + V(0, 0, .0), (last + P[i]) / 2 - V(0, .06, 0), P[i]], .014, "#d3302b", MAT, 0, 5)
        last = P[i]


# ================================================================= 12. Home
@shot("eve", 84.24, "village", "gold", (0, (-2.6, 1.7, 10.0), (.55, 2.0, -.6), 52, -2), (1, (-1.8, 1.7, 8.4), (.75, 1.9, .2), 50, 0), shadow=((0, 0, 0), 20))
def s43(m, t, T):
    (h, H), o = march(m, T - 84.24, asker, V(.9, 0, 5.0), pi + .12, .70, 2.3, mood="smile", id="baba", hands=lambda o, A: [o + A @ V(-.75, 2.7 + .25 * sin(T * 9), .2), o + A @ V(.55, 1.5, .1)])
    A = rot(pi + .12)
    puff(m, o + A @ V(.62, 1.02, .05), (.46, .85, .52), "#8d9a5c", MAT, A, .6, .035)
    march(m, T - 84.24, cocuk, V(-.6, 0, -6.6), .20, 1.0, 3.4, scale=.68, mood="laugh", id="kiz", lean=.16,
          hands=lambda o, A: [o + A @ V(-.85, 2.6 + .1 * sin(T * 11), .55), o + A @ V(.85, 2.6 - .1 * sin(T * 11), .55)])
    p = V(-2.6, 0, -2.6)
    stand(m, T, kadin, p, .5, "surprised" if T < 85.2 else "laugh", [p + V(-.28, 2.4, .55), p + V(.28, 2.4, .55)], turn=.2)


@shot("kucak", 86.06, "village", "gold", (0, (-1.9, 2.3, 7.0), (-.1, 2.1, 0), 47, 1), (1, (.8, 2.6, 6.5), (-.25, 2.4, 0), 47, -1), shadow=((0, 0, 0), 16), sd=0.13)
def s44(m, t, T):
    u = ease(86.2, 86.85, T)
    p = V(-.62, 0, 0)
    sway = .08 * sin(T * 2.6)
    q = V(.62 - .20 * u, lerp(0, 1.18, u), .12)
    crouch = -.45 * (1 - u)
    bare = T > 86.0
    m.bare = ("Asker",) if bare else ()
    mid = q + V(0, 1.45, 0)
    stand(m, T, asker, p, .72, "blink", [mid + V(-.30, .15, .38), mid + V(.24, -.35, -.10)], bob=crouch, bank=sway, turn=-.12, nod=.05, id="baba")
    a = q
    s = .68
    feet = [(a + V(-.16, 0 if u < .05 else -.08, .10), None), (a + V(.16, 0 if u < .05 else .02, -.12), None)]
    grip = [a + (V(-.95, 2.55, .30)), a + (V(-.75, 2.45, .72))]
    stand(m, T, cocuk, a, -.62, "laugh", grip, s, feet=feet, bank=.10 + sway, turn=.25, id="kiz")
    def path(q):
        return V(-2.35 + .5 * ease(86.2, 86.85, q), 0, -1.6)
    k = path(T)
    glide(m, T, kadin, path, ((86.2, 86.85, 3),), "blink", [k + V(-.2, 2.3, .55), k + V(.3, 2.3, .55)], twist=lambda q: .35, turn=.3, bank=.05 * sin(T * 2))
    for i in range(6):
        v = ((T - 86.6) * .55 + i / 6) % 1
        if T > 86.6 + v / .55 * .5:
            c = V(-1.4 + .55 * i, 3.0 + 1.7 * v, .4 * sin(i * 3))
            z = .12 * (1 - v) + .02
            for d in (-1, 1):
                ball(m, c + V(d * z * .55, z * .5, 0), (z * .75, z * .75, z * .4), "#e2463f", RUB, ink=.012, n=9, r=7)
            turned(m, c + V(0, z * .75, 0), [.001, z * 1.18], [-z * 2.0, 0], "#e2463f", RUB, eye3, .010, 9, .4)
    goose(m, V(2.25, 0, .5), -.8, T, 1.05, flap=.4 * abs(sin(T * 8)))


# ================================================================= 13. The last word
@shot("camur", 88.08, "mud", "gold", (0, (4.2, .75, 10.4), (.2, 2.9, 0), 52, 3), (1, (3.0, 1.5, 9.0), (.1, 2.4, 0), 50, -1), shadow=((0, 0, 0), 18))
def s45(m, t, T):
    s = ease(88.6, 90.5, T)
    c = V(0, -.15 - 1.55 * s, 0)
    STEEL.put(m, c, rot(.42) @ tilt(.10 + .15 * s) @ roll(.07 * s))
    for i in range(16):
        a = i * 2 * pi / 16
        r = 1 + .06 * sin(i * 3)
        ball(m, rot(.42) @ V(2.9 * r * sin(a), .02, 4.7 * r * cos(a)), V(.95, .22 + .16 * s, .75), "#7a5434", LEAF, rot(a), .04, 13, 7)
    for i in range(6):
        u = (T * 1.1 + i / 6) % 1
        b = rot(.42) @ V(2.7 * sin(i * 2.1), .12, 3.9 * cos(i * 2.1))
        ball(m, b, .05 + .22 * u, "#8a6240", RUB, ink=.02, n=11, r=7)
    R = rot(.42) @ tilt(.10 + .15 * s) @ roll(.07 * s)
    goose(m, c + R @ V(-.4, 3.55, .1), .35, T, 1.2, look=.35 * sin(T * 2), beak=.12 * pulse(T, 90.1, 90.5))


def shadow_tank(m, p, s, t):
    """Flattened silhouette on the plaster."""
    v = MINI.v.copy()
    keep = v[:, 9] != 3
    q = v[:, :3].astype(float)
    x, y = q[:, 2] * s, q[:, 1] * s
    v[:, 0] = p[0] - x
    v[:, 1] = p[1] + y
    v[:, 2] = -5.98 + .012 * q[:, 0] / 3
    v[:, 3:6] = V(0, 0, 1)
    v[:, 9] = 93
    v[:, 10] = rgb("#4a2a33")
    i = MINI.i.reshape(-1, 3)
    i = i[keep[i].all(1)].ravel()
    m.v.append(v)
    m.i.append(i + m.count)
    m.count += len(v)


@shot("golge", 90.74, "void", "warm", (0, (-4.9, 2.4, 7.9), (-2.9, 4.1, -4), 57, -2), (.42, (-2.8, 2.5, 8.2), (-1.0, 4.0, -4), 56, 0), (.70, (1.6, 2.6, 8.4), (3.0, 3.0, -1), 53, 1), (1, (3.2, 2.7, 6.2), (3.9, 2.8, -.5), 48, 0), shadow=((0, 0, 0), 14), sd=.22)
def s46(m, t, T):
    j = .012 * sin(T * 40)
    shadow_tank(m, V(-1.3, 1.1 + .08 * sin(T * 3), 0), 1.62, T)
    a = V(-3.7, 0, -.8)
    stand(m, T, general, a, 1.6, "grit", [a + V(-.75, 2.9 + .1 * sin(T * 30), -.2), a + V(.55, 2.7 + .1 * sin(T * 27), -.5)], .86, lean=-.20, turn=-.55, bank=j, bob=-.12)
    b = V(-5.3, 0, -1.6)
    stand(m, T, subay, b, 1.5, "surprised", [b + V(-.5, 2.8, -.3), b + V(.6, 2.8, -.4)], .86, lean=-.15, turn=-.55, bank=-j, bob=-.2)
    p = V(4.4, 0, -.6)
    c = p + V(-1.05, 2.25 + .05 * sin(T * 3), .85)
    MINI.put(m, c, rot(-pi / 2 + .25), .115, warp=soft(T, 1, .01))
    rod(m, c + V(0, .02, 0), c - V(0, .42, 0), .025, "#8a5f38", WOOD, .015, 7)
    m.bare = ("Ressam",)
    stand(m, T, ressam, p, -.22, "wink" if T > 92.75 else "smile", [c - V(0, .42, -.05), p + V(.55, 1.5, .3)], turn=lerp(-.3, .12, ease(92.5, 92.75, T)))
    L = V(5.9, 1.75, 1.6)
    puff(m, L - up * 1.2, (.9, 1.3, .9), "#a5764a", WOOD, e=.1)
    A = rot(-1.95)
    turned(m, L, [.001, .30, .34, .36, .30], [-.45, -.45, 0, .12, .10], "#3f6a55", METAL, A @ tilt(pi / 2), .035, 23)
    ball(m, L + A @ V(0, 0, .08), (.25, .25, .10), "#fff0ae", GLOW, A, 0)
    m.uniforms.update(flash=.07, burst=tuple(L + A @ V(0, .2, 1.2)))


@shot("son", 93.36, "field", "front", (0, (1.6, 1.7, 7.0), (-.4, 4.6, -7), 57, -2), (1, (2.7, .80, 5.5), (-.65, 3.7, -6.2), 57, 2), shadow=((0, 0, -3), 22), sd=0.15)
def s47(m, t, T):
    # walks into the opening frame, so the Short loops
    clock = T - LENGTH
    signpost(m, V(-2.50, 0, -4.4), 0, 1.75, 1.55, 1.70, .22)
    carry(m, clock, Z0, dict(Kaptan="deadpan", Ressam="wink", Dekorcu="smile", Sesci="smile"), goose_on=True)


# ================================================================= assembly
FN, shots = {}, []
PLAN.sort(key=lambda p: p["start"])
for p, n in zip(PLAN, PLAN[1:] + [dict(start=LENGTH)]):
    a, b = p["start"], n["start"]
    keys = [(a + u * (b - a), *rest) for u, *rest in p["cams"]]
    shots.append(Shot(p["name"], a, keys, light=p["light"], shadow=p["shadow"], sd=p["sd"], rim=p["rim"]))
    FN[p["name"]] = (p["fn"], a, b)
    kit.SHOTSET[p["name"]] = p["where"]


def animate(m, t):
    register(m)
    fn, a, b = FN[m.shot]
    fn(m, t - a, t)


def world(m):
    m.ball(V(0, -300, 0), .01, 90)  # real sets load per shot, see kit.select


scene = Scene(length=LENGTH, shots=shots, world=world, animate=animate, cast=CAST, caption_words=3)
