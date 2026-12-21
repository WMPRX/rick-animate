"""Vehicles, animals and scenery. Metres-ish units, +Z forward, origin on the ground."""
from math import cos, pi, sin

import numpy as np

from engine.core import V, ease, eye3, lerp, roll, rot, tilt, unit, up
from kit import *  # noqa: F403

GREEN, DARK, RUBBER = "#6f8a43", "#3b3338", "#4a3f45"


def tank_body(m, steel=False, lod=0, paint=None):
    """Sherman silhouette. The balloon is pillowy and seamed, the steel one is hard and riveted."""
    e = .16 if steel else .42
    k = METAL if steel else RUB
    col = paint or ("#59654a" if steel else GREEN)
    w = .055
    N, M = (25, 13) if lod == 0 else (13, 7)
    for d in (-1, 1):
        puff(m, V(d * 1.62, .78, 0), (.98, 1.52, 7.7), DARK if steel else RUBBER, k, e=.40, ink=w, n=N, r=M)
        puff(m, V(d * 1.62, 1.52, 0), (1.14, .20, 7.2), col, k, e=e, ink=w, n=N, r=9)
        for i in range(5):
            c = V(d * 2.13, .62, -2.35 + i * 1.18)
            turned(m, c, [.001, .44, .47, .40, .001], [0, 0, .06, .14, .15], col, k, roll(-d * pi / 2), .035, 17 if lod else 21)
            if not lod:
                turned(m, c + V(d * .14, 0, 0), [.001, .15, .13, .001], [0, 0, .06, .07], "#2b2529", k, roll(-d * pi / 2), 0, 13)
        if not lod:
            for i in range(15):
                puff(m, V(d * 1.62, 1.57 if i % 2 else .045, -3.2 + i * .457), (1.02, .06, .12), "#262024", MAT, e=.3, ink=0, n=9, r=5)
    puff(m, V(0, 1.40, -.30), (2.7, 1.10, 6.2), col, k, e=e, ink=w, n=N, r=M)
    puff(m, V(0, 1.72, 2.75), (2.66, .34, 1.9), col, k, tilt(.72), e, w, N, 9)
    puff(m, V(0, 2.10, -.35), (3.3, .72, 5.2), col, k, e=e, ink=w, n=N, r=M)
    turned(m, V(0, 2.38, .05), [1.0, 1.42, 1.47, 1.32, .9, .001] if not steel else [1.2, 1.45, 1.42, 1.25, 1.1, .001],
           [0, .10, .52, .92, 1.14, 1.17] if not steel else [0, .05, .60, 1.0, 1.08, 1.09], col, k, eye3, w, 33 if not lod else 17, 1.18)
    puff(m, V(0, 2.93, 1.55), (1.15, .72, .75), col, k, e=e, ink=w, n=N, r=M)
    b = [.001, .25, .22, .205, .20, .27, .27, .001] if not steel else [.001, .19, .17, .155, .15, .215, .215, .001]
    turned(m, V(0, 2.95, 1.75), b, [0, 0, 1.0, 2.2, 3.05, 3.1, 3.5, 3.5], col, k, tilt(pi / 2), .045, 17)
    turned(m, V(0, 2.95, 5.26), [.001, .13], [0, 0], "#1d171b", MAT, tilt(pi / 2), 0, 13)
    turned(m, V(.42, 3.5, -.35), [.45, .47, .40, .001], [0, .16, .24, .25], col, k, eye3, .04, 21)
    if paint:
        return
    if lod:
        star(m, V(0, 3.565, .5), .55, tilt(-pi / 2))
        for d in (-1, 1):
            star(m, V(d * 1.70, 2.12, .1), .33, rot(d * pi / 2))
        return
    for d in (-1, 1):
        star(m, V(d * 1.70, 2.12, .1), .30, rot(d * pi / 2))
        star(m, V(d * 1.44, 2.94, -.15), .36, rot(d * pi / 2) @ tilt(-.10))
        ball(m, V(d * 1.05, 2.22, 2.42), (.17, .17, .12), "#ffe9a8", RUB, ink=.03)
        rod(m, V(d * .55, 1.35, 3.62), V(d * .55, 1.35, 3.80), .09, DARK, k)
    star(m, V(0, 1.99, 3.02), .36, tilt(-.85))
    star(m, V(-.35, 3.56, .45), .42, tilt(-pi / 2))
    if steel:
        for d in (-1, 1):
            for i in range(9):
                ball(m, V(d * 1.655, 2.33, -2.7 + i * .58), .045, "#3a4430", METAL, ink=0, n=7, r=5)
        for i in range(7):
            ball(m, V(-.96 + i * .32, 1.52, 3.40), .05, "#3a4430", METAL, ink=0, n=7, r=5)
    else:
        # seams and an air valve with a stopper
        for z in (-2.3, .9):
            tube(m, [V(x, 2.10 + .375 * (1 - abs(x / 1.66) ** 5), z) for x in np.linspace(-1.655, 1.655, 21)], .018, "#4a5f2d", MAT, 0, 6)
        rod(m, V(1.1, 1.62, -3.55), V(1.1, 1.62, -3.85), .11, "#2a2529", RUB)
        rod(m, V(1.1, 1.62, -3.85), V(1.1, 1.62, -3.98), .15, "#d8453a", RUB)


BALLOON, STEEL = Proto(tank_body), Proto(tank_body, True)
MINI, MINISTEEL = Proto(tank_body, False, 1), Proto(tank_body, True, 1)
GREY, MINIGREY = Proto(tank_body, True, 0, "#6d7680"), Proto(tank_body, True, 1, "#6d7680")


def soft(t=0, air=1.0, wob=.0, droop=0.0, poke=None):
    """Deformation of the balloon tank. air 0 flat sheet to 1 firm."""
    def warp(q):
        q = q.copy()
        x, y, z = q.T
        gun = np.clip((z - 2.0) / 3.2, 0, 1) * (y > 2.45)
        y = y - (droop * 2.6 + (1 - air) * 2.4) * gun ** 2
        f = 1 - air
        lump = 1 + .16 * f * np.sin(3 * x + 2 * z + 5) + wob * np.sin(2.1 * z + 11 * t) * (y / 3)
        y = .05 * f + y * (.04 + .96 * air) * lump
        side = 1 + .18 * f * np.sin(5 * z + 1)
        x = x * side + wob * .5 * np.sin(y * 2.2 + 13 * t) * (y / 3)
        if poke is not None:
            c, r, d = poke
            g = np.exp(-((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) / r ** 2)
            x = x + d[0] * g
            y = y + d[1] * g
            z = z + d[2] * g
        return np.stack((x, np.maximum(y, .01), z), 1)
    return warp


def truck_body(m, speakers=False, col="#66803f"):
    for x in (-1.05, 1.05):
        for z in (-2.6, -1.3, 2.1):
            c = V(x, .58, z)
            turned(m, c - V(.19 * np.sign(x), 0, 0), [.001, .5, .58, .58, .5, .001], [0, 0, .06, .32, .38, .38], "#2c262b", MAT, roll(-np.sign(x) * pi / 2), .04, 23)
            turned(m, c + V(.19 * np.sign(x), 0, 0), [.001, .27, .24, .001], [0, 0, .06, .07], col, MAT, roll(-np.sign(x) * pi / 2), .02, 17)
    puff(m, V(0, .98, -.2), (2.0, .28, 6.6), "#3b4a2b", e=.2, ink=.04)
    puff(m, V(0, 1.55, 2.35), (1.55, 1.05, 1.9), col, e=.24, ink=.045)
    puff(m, V(0, 1.45, 3.33), (1.25, .8, .10), "#2f3a26", e=.2, ink=.03)
    for i in range(6):
        puff(m, V(-.45 + i * .18, 1.45, 3.40), (.06, .74, .06), col, e=.4, ink=.012, n=9, r=7)
    for d in (-1, 1):
        ball(m, V(d * .88, 1.62, 3.18), (.2, .2, .15), "#fff0ae", GLOW if speakers else MAT, ink=.04)
        puff(m, V(d * 1.02, 1.16, 2.15), (.5, .12, 1.7), col, e=.3, ink=.035)
        star(m, V(d * .785, 1.6, 2.3), .30, rot(d * pi / 2))
    puff(m, V(0, 2.0, .75), (2.05, 1.65, 1.45), col, e=.18, ink=.045)
    puff(m, V(0, 2.42, 1.49), (1.6, .62, .06), "#bfe0ea", RUB, e=.25, ink=.03)
    for d in (-1, 1):
        puff(m, V(d * 1.035, 2.38, .75), (.05, .62, .8), "#bfe0ea", RUB, e=.25, ink=.03)
    puff(m, V(0, 1.35, -1.9), (2.3, .22, 3.6), "#8b6238", WOOD, e=.14, ink=.04)
    if not speakers:
        for d in (-1, 1):
            puff(m, V(d * 1.12, 1.78, -1.9), (.10, .65, 3.6), "#8b6238", WOOD, e=.14, ink=.035)
        a = np.linspace(-pi / 2, pi / 2, 13)
        q = np.stack([np.stack((1.16 * np.sin(a), 2.0 + 1.35 * np.cos(a) ** .7, 0 * a + z), 1) for z in np.linspace(-3.7, -.1, 8)])
        m.add(q, CAMO, rgb("#7c8a4c"), closed=False)
        return


TRUCK, SPKTRUCK = Proto(truck_body), Proto(truck_body, True)


def speaker(m, p, R, s=1.0, pump=0.0):
    """One loudspeaker facing local +Z. pump pushes the cone."""
    puff(m, p, s * V(1.9, 1.9, 1.15), "#7a5230", WOOD, R, .12, .045)
    f = p + R @ (s * V(0, 0, .60))
    ring(m, f, s * .80, s * .06, "#d8b25a", R, METAL)
    prof = [.78, .52, .30, .001]
    z = np.array([0, -.16, -.26, -.26]) + V(0, .5, 1, 1) * pump
    turned(m, f, [s * r for r in prof], [s * h for h in z], "#4a434b", MAT, R @ tilt(pi / 2), 0, 33)
    ball(m, f + R @ (s * V(0, 0, -.17 + pump)), s * V(.26, .26, .16), "#d8453a", RUB, R, .02)
    for a in range(4):
        q = roll(pi / 4 + a * pi / 2) @ V(1.17, 0, 0)
        ball(m, f + R @ (s * q), s * .06, "#d8b25a", METAL, R, .012, 9, 7)


def speakers(m, p, R, t, amp=1.0):
    pump = .07 * amp * abs(sin(t * 17))
    for x, y, s in ((-.62, 2.45, .66), (.62, 2.45, .66), (0, 3.98, .98)):
        speaker(m, p + R @ V(x, y, -2.0), R @ rot(pi), s, pump)


def waves(m, c, R, t, n=5, reach=9.0, speed=5.2, col="#fff3b8", r0=.5, r1=2.6, w=.024):
    for j in range(n):
        u = (t * speed / reach + j / n) % 1
        ring(m, c + R @ V(0, 0, .1 + reach * u), r0 + r1 * u, w * (1 - u) + .004, col, R)


def plane_body(m, col, star_on=True, prop=True):
    turned(m, V(0, 0, 0), [.001, .40, .62, .74, .74, .55, .30, .12, .001], [-4.0, -3.9, -2.5, -.6, 1.0, 2.2 - .2, 2.45, 2.7, 2.72][::1], col, RUB, tilt(pi / 2), .05, 29)
    puff(m, V(0, -.12, .75), (9.2, .20, 1.75), col, RUB, e=.55, ink=.05, n=33)
    puff(m, V(0, .10, -3.45), (3.3, .13, .95), col, RUB, e=.55, ink=.045)
    puff(m, V(0, .75, -3.5), (.13, 1.5, .95), col, RUB, e=.5, ink=.045)
    ball(m, V(0, .62, .15), (.40, .42, .95), "#bfe0ea", RUB, ink=.04)
    if star_on:
        for d in (-1, 1):
            star(m, V(d * 3.2, .03, .75), .60, tilt(-pi / 2) @ roll(pi))
            star(m, V(d * .735, .05, -1.2), .36, rot(d * pi / 2))
    else:
        for d in (-1, 1):
            puff(m, V(d * 3.3, 0, .75), (.35, .03, 1.5), "#e8c33c", e=.2, ink=0)
            puff(m, V(d * 3.3, -.235, .75), (.35, .03, 1.5), "#e8c33c", e=.2, ink=0)
    if prop:
        propeller(m, V(0, 0, 2.72), 0)


def propeller(m, p, a, R=eye3, col="#d8b25a"):
    ball(m, p, (.20, .20, .28), "#c43a34", RUB, R, .03, 13, 9)
    for i in range(3):
        B = R @ roll(a + i * 2 * pi / 3)
        puff(m, p + B @ V(0, .68, 0), (.20, 1.25, .06), col, e=.7, ink=.028, n=13, r=9, R=B)


DUMMY = Proto(plane_body, "#7d9150", True, False)
RECON = Proto(plane_body, "#77838c", False, False)


def goose(m, p, yaw=0, t=0, s=1.0, peck=0.0, look=0.0, flap=0.0, beak=0.0):
    """Our witness. peck 0..1 stretches the neck forward and down."""
    A = rot(yaw)

    def w(x, y, z):
        return p + A @ (s * V(x, y, z))
    bob = .02 * sin(t * 5)
    ball(m, w(0, .62 + bob, -.05), s * V(.33, .31, .52), "#fffdf6", MAT, A @ tilt(-.12), .03)
    ball(m, w(0, .78 + bob, -.56), s * V(.15, .10, .22), "#fffdf6", MAT, A @ tilt(.5), .025, 13, 9)
    for d in (-1, 1):
        ball(m, w(d * (.31 + .25 * flap), .70 + bob + .3 * flap, -.10), s * V(.08 + .28 * flap, .20, .38), "#ece8e4", MAT, A @ roll(d * (.12 + .9 * flap)), .025, 15, 9)
        rod(m, w(d * .13, .36, .02), w(d * .13, .04, .05), .028 * s, "#f08a24", ink=.015, n=8)
        puff(m, w(d * .13, .035, .14), s * V(.19, .05, .27), "#f08a24", R=A, e=.7, ink=.015, n=13, r=7)
    a = V(0, .82 + bob, .30)
    top = lerp(V(.02 * sin(t * 3), 1.52 + bob, .44), V(0, 1.12, 1.02), peck)
    mid = lerp(V(0, 1.22, .24), V(0, 1.16, .56), peck)
    u = np.linspace(0, 1, 13)[:, None]
    path = (1 - u) ** 2 * a + 2 * u * (1 - u) * (2 * mid - .5 * (a + top)) + u ** 2 * top
    tube(m, [w(*q) for q in path], np.linspace(.155, .105, 13) * s, "#fffdf6", MAT, .028, 11)
    H = A @ rot(look) @ tilt(.05 + .25 * peck)
    h = w(*top)
    ball(m, h, s * V(.165, .155, .20), "#fffdf6", MAT, H, .028, 17, 11)
    for q, o in ((.03, -beak), (-.02, beak)):
        puff(m, h + H @ (s * V(0, q - .015, .285)), s * V(.17, .07, .27), "#f08a24", MAT, H @ tilt(o), .8, .02, 13, 7)
    for d in (-1, 1):
        ball(m, h + H @ (s * V(d * .13, .045, .075)), s * V(.034, .043, .034), "#1d141b", MAT, H, 0, 9, 7)
        rod(m, h + H @ (s * V(d * .10, .125, .15)), h + H @ (s * V(d * .175, .085 + .035, .02)), .014 * s, "#1d141b", ink=0, n=6)
    return h + H @ (s * V(0, 0, .42))


def tree(m, p, s=1.0, col="#6fa23c", seed=0):
    r = np.random.default_rng(seed)
    p = np.asarray(p, float)
    tube(m, [p - up * .3, p + V(.08, 1.3, 0) * s, p + V(0, 2.8, 0) * s], [.30 * s, .20 * s, .15 * s], "#7a5236", WOOD, .045, 9)
    for i, (x, y, z, q) in enumerate([(0, 3.9, 0, 1.55), (-1.1, 3.2, .3, 1.05), (1.15, 3.35, -.2, 1.10), (.2, 3.1, .9, .95), (.3, 4.95, -.2, 1.0)]):
        ball(m, p + s * V(x + r.uniform(-.2, .2), y + r.uniform(-.2, .2), z), s * q * V(1, .9, 1), col, LEAF, rot(r.uniform(0, 6)), .06, 17, 11)


def poplar(m, p, h=9.0, col="#5c8f3a", seed=0):
    p = np.asarray(p, float)
    rod(m, p - up * .2, p + up * h * .3, .16, "#7a5236", WOOD, .04, 8)
    turned(m, p + up * h * .12, [.001, .55, .95, 1.05, .82, .42, .001], np.array([0, .06, .22, .42, .66, .85, .9]) * h, col, LEAF, rot(seed), .065, 15)


def hedge(m, a, b, h=1.3, col="#4f8433", seed=0, step=1.15):
    r = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(2, int(np.linalg.norm(b - a) / step))
    for i in range(n):
        c = lerp(a, b, (i + .5) / n) + V(r.uniform(-.2, .2), h * .42, r.uniform(-.2, .2))
        ball(m, c, V(.95, h * r.uniform(.52, .72), .85), col, LEAF, rot(r.uniform(0, 6)), .055, 13, 9)


def bush(m, p, s=1.0, col="#5b9438", seed=0):
    r = np.random.default_rng(seed)
    for i in range(4):
        ball(m, p + s * V(r.uniform(-.7, .7), .42 + .25 * r.random(), r.uniform(-.4, .4)), s * r.uniform(.45, .75), col, LEAF, rot(i), .045, 13, 9)


def cottage(m, p, yaw=0, w=6.0, h=3.4, wall="#e9dcc0", roof="#c0563a", shutter="#3f78b8", glow=False):
    A = rot(yaw)

    def b(x, y, z, a, c, d, col, k=MAT, R=eye3, e=.08, ink=.05):
        puff(m, p + A @ V(x, y, z), (a, c, d), col, k, A @ R, e, ink)
    d = .75 * w
    b(0, h / 2 - .2, 0, w, h + .4, d, wall, STONE)
    for j in range(9):
        f = j / 9
        b(0, h + f * w * .30 + .12, 0, w * (1 - f) - .1, w * .036, d - .1, wall, STONE, ink=0)
    for s in (-1, 1):
        b(s * w * .285, h + w * .155, 0, w * .72, .24, d + .9, roof, WOOD, roll(-s * .56))
    b(w * .28, h + w * .30, -.4, .75, 1.7, .75, "#b9694c", STONE)
    pane = "#ffd257" if glow else "#4a6d86"
    for s in (-1, 1):
        z = d / 2 + .03
        b(s * w * .29, h * .55, z, 1.05, 1.25, .08, pane, GLOW if glow else MAT)
        b(s * w * .29, h * .55, z + .05, .07, 1.25, .06, "#f7efdc", ink=0)
        b(s * w * .29, h * .55, z + .05, 1.05, .07, .06, "#f7efdc", ink=0)
        for q in (-1, 1):
            b(s * w * .29 + q * .82, h * .55, z + .05, .50, 1.35, .08, shutter, WOOD)
        b(s * w * .29, h * .55 - .78, z + .16, 1.25, .26, .30, "#a4623c", WOOD)
        for i in range(5):
            ball(m, p + A @ V(s * w * .29 - .5 + i * .25, h * .55 - .58, z + .2), .13, ["#e2463f", "#ffd24d", "#f08bb0"][i % 3], LEAF, ink=.025, n=9, r=7)
    b(0, 1.05, d / 2 + .03, 1.15, 2.2, .10, shutter, WOOD)
    ball(m, p + A @ V(.40, 1.05, d / 2 + .13), .06, "#e8c04a", METAL, ink=.02, n=9, r=7)


def church(m, p, s=1.0):
    def b(x, y, z, a, c, d, col, k=MAT, e=.08):
        puff(m, p + s * V(x, y, z), s * V(a, c, d), col, k, eye3, e, .06)
    b(0, 2.2, 0, 5, 5, 8, "#dccfb4", STONE)
    b(0, 5.5, 3.2, 2.8, 11, 2.8, "#e4d8be", STONE)
    b(0, 8.8, 4.62, 1.0, 1.4, .1, "#3a4c63")
    turned(m, p + s * V(0, 11, 3.2), s * np.array([2.1, 1.0, .001]), s * np.array([0, 2.2, 5.2]), "#5c6f86", WOOD, rot(pi / 4), .06, 5)
    rod(m, p + s * V(0, 16, 3.2), p + s * V(0, 17.2, 3.2), .06 * s, "#d8b25a", METAL)
    rod(m, p + s * V(-.4, 16.8, 3.2), p + s * V(.4, 16.8, 3.2), .06 * s, "#d8b25a", METAL)


def hay(m, p, s=1.0, yaw=0):
    turned(m, p + up * s * .0, s * np.array([.001, 1.1, 1.25, 1.1, .62, .001]), s * np.array([0, 0, .7, 1.5, 2.2, 2.5]), "#e2b64a", LEAF, rot(yaw), .055, 21)


def fence(m, a, b, n=8, h=1.1, col="#a5764a"):
    a, b = np.asarray(a, float), np.asarray(b, float)
    for i in range(n + 1):
        c = lerp(a, b, i / n)
        rod(m, c - up * .1, c + up * h, .075, col, WOOD, .035, 8)
    for y in (.45, .85):
        rod(m, a + up * h * y, b + up * h * y, .05, col, WOOD, .03, 8)


def wall_stone(m, a, b, h=1.25, col="#c9bda2"):
    a, b = np.asarray(a, float), np.asarray(b, float)
    yaw = np.arctan2(-(b - a)[2], (b - a)[0])
    L = np.linalg.norm(b - a)
    puff(m, (a + b) / 2 + up * h / 2, (L, h, .6), col, STONE, rot(yaw), .06, .05)
    r = np.random.default_rng(int(L * 10))
    for i in range(int(L / .62)):
        c = lerp(a, b, (i + .5) * .62 / L)
        puff(m, c + up * (h + .06), (.60, .24 + .08 * r.random(), .72), "#d6cbb2", MAT, rot(yaw), .45, .035, 13, 7)


def crate(m, p, s=1.0, yaw=0, tile=9):
    A = rot(yaw)
    puff(m, p + up * .6 * s, s * V(1.5, 1.2, 1.1), "#b9864a", WOOD, A, .1, .04)
    decal(m, p + up * .6 * s + A @ V(0, 0, .565 * s), 1.35 * s, 1.05 * s, tile, A)


def signpost(m, p, tile, w=1.6, h=1.3, y=2.0, yaw=0, frame="#8a5f38", roll_=0.0):
    A = rot(yaw)
    rod(m, p - up * .2, p + up * (y + h * .3), .07, "#8a5f38", WOOD, .035, 9)
    decal(m, p + up * y + A @ V(0, 0, .14), w, h, tile, A @ roll(roll_), frame, .08)


def lamp(m, p, on=True, s=1.0):
    turned(m, p, s * np.array([.42, .40, .16, .06, .001]), s * np.array([0, .05, .24, .34, .36]), "#3f6a55", METAL, eye3, .03, 23)
    ball(m, p + up * .02 * s, .15 * s, "#ffe79a" if on else "#7a7466", GLOW if on else MAT, ink=0)


def cloth(m, a, b, c, d, t=0, sag=.35, col="#7c8a4c", k=CAMO, n=17, wave=.05):
    """Sheet through four corners a-b / d-c."""
    a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d))
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    u, v = u[..., None], v[..., None]
    q = (1 - v) * ((1 - u) * a + u * b) + v * ((1 - u) * d + u * c)
    q[..., 1] -= (sag * np.sin(pi * u) * np.sin(pi * v) - wave * np.sin(7 * u + 5 * v + 6 * t))[..., 0]
    uv = np.concatenate((u * 4, 0 * u, v * 4), 2)
    m.add(q, k, rgb(col), uv=uv, closed=False)
    edge = np.concatenate((q[0], q[1:, -1], q[-1, ::-1][1:], q[::-1, 0][1:]))
    tube(m, edge, .025, "#24151f", MAT, 0, 6)
    return q
