"""Static worlds. Each shot names one."""
from math import cos, pi, sin

import numpy as np

from engine.characters import pose
from engine.core import V, eye3, lerp, roll, rot, tilt, up
from kit import *  # noqa: F403
from props import *  # noqa: F403


def ground(m, k, s=160., y=0.0, n=9, col="#ffffff", x0=0, z0=0):
    a = np.linspace(-s, s, n)
    x, z = np.meshgrid(a, a)
    q = np.stack((x + x0, 0 * x + y, z + z0), 2)
    m.add(q, k, rgb(col), n=np.broadcast_to(up, q.shape))


def patch(m, k, x0, x1, z0, z1, y=.015, n=2):
    x, z = np.meshgrid(np.linspace(x0, x1, n), np.linspace(z0, z1, n))
    q = np.stack((x, 0 * x + y, z), 2)
    m.add(q, k, 0, n=np.broadcast_to(up, q.shape))


def path(m, pts, w, k=DIRT, y=.02):
    pts = np.asarray(pts, float)
    a = np.gradient(pts, axis=0)
    s = np.stack((-a[:, 2], 0 * a[:, 0], a[:, 0]), 1)
    s /= np.linalg.norm(s, axis=1)[:, None]
    q = np.stack((pts + s * w / 2, pts - s * w / 2), 1) + up * y
    m.add(q, k, 0, n=np.broadcast_to(up, q.shape))


def meadow(m, seed=0, near=26, count=2600, keep=lambda p: np.ones(len(p), bool), far=70):
    """Grass density falls with distance; flowers in drifts."""
    r = np.random.default_rng(seed)
    d = near * r.random(count) ** .6
    a = r.uniform(0, 2 * pi, count)
    p = np.stack((d * np.sin(a), 0 * d, d * np.cos(a)), 1)
    p = p[keep(p)]
    for j in range(4):
        blades(m, p, .30 + .08 * j, ["#5f9a2e", "#8dbb3f", "#4c8230", "#b7cc55"], r, .22, .032)
    f = p[: len(p) // 9]
    for col, h in (("#e23b36", .52), ("#fff6e6", .45), ("#f6c93d", .48)):
        c = f[r.integers(0, len(f), len(f) // 3)] + r.uniform(-.5, .5, (len(f) // 3, 3)) * V(1, 0, 1)
        blades(m, c, h, "#5f9a2e", r, .01, .014, .1)
        for q in c:
            hh = h * r.uniform(.8, 1.15)
            ball(m, q + up * hh, (.075, .05, .075), col, MAT, ink=.014, n=7, r=5)


def horizon(m, r0=62, village=True, seed=2):
    """Hills, poplar rows and a village skyline."""
    r = np.random.default_rng(seed)
    for i in range(22):
        a = i * 2 * pi / 22
        ball(m, V((r0 + 45) * sin(a), -7, (r0 + 45) * cos(a)), (30, r.uniform(12, 19), 20), ["#7fb048", "#93bd55", "#6ea24a"][i % 3], LEAF, rot(a), .16, 17, 9)
    for i in range(34):
        a = i * 2 * pi / 34 + r.uniform(-.05, .05)
        q = V((r0 + r.uniform(-8, 8)) * sin(a), 0, (r0 + r.uniform(-8, 8)) * cos(a))
        if i % 3:
            poplar(m, q, r.uniform(8, 13), ["#5c8f3a", "#4d8038"][i % 2], i)
        else:
            tree(m, q, r.uniform(1.4, 2.0), "#6fa23c", i)
    for i in range(8):
        a = i * 2 * pi / 8 + .3
        c = V(40 * sin(a), 0, 40 * cos(a))
        s = V(cos(a), 0, -sin(a)) * 11
        hedge(m, c - s, c + s, 1.8, "#4f8433", i, 1.6)


@stage_set("field")
def field(m):
    ground(m, GRASS)
    patch(m, FIELD, -36, -10, -46, -14)
    patch(m, FIELD, 12, 40, -40, -10)
    path(m, [V(x, 0, 11.5 + 1.2 * sin(x * .12)) for x in np.linspace(-60, 60, 41)], 3.6)
    horizon(m)
    church(m, V(-20, 0, -50), 1.0)
    for x, z, y, c, s in ((-11, -47, .25, "#c0563a", "#3f78b8"), (-29, -44, .5, "#b04a3c", "#4b8a5a"), (3, -52, -.1, "#c86a3e", "#3f78b8")):
        cottage(m, V(x, 0, z), y, 7, 3.9, roof=c, shutter=s)
    for x, z, s in ((-15, -18, 1.2), (-19, -23, 1.1), (17, -16, 1.25), (24, -22, 1.2), (19, -27, 1.1)):
        hay(m, V(x, 0, z), s)
    hedge(m, V(-34, 0, -13), V(-9, 0, -13), 1.4, seed=5)
    fence(m, V(9, 0, 8.6), V(28, 0, 8.6), 12)
    tree(m, V(-13.5, 0, 3), 1.35, seed=9)
    tree(m, V(15, 0, -4), 1.5, "#7aab42", seed=4)
    # the farm wall where the villagers stand, far to the +Z side
    wall_stone(m, V(-9, 0, 25), V(9, 0, 25), 1.35)
    cottage(m, V(9.5, 0, 32), pi + .35, 6.4)
    tree(m, V(-8, 0, 29), 1.3, seed=12)
    bush(m, V(-6.2, 0, 24.2), .8, seed=3)
    bush(m, V(5.6, 0, 24.3), .7, seed=6)
    meadow(m, 1, 28, 2300, lambda p: abs(p[:, 2] - 11.5) > 2.2)


def soldier_row(m, spec, seed):
    pose(m, seed * 1.7, spec, V(0, 0, 0), turn=[-.12, .1, 0][seed % 3], expression="deadpan", id=f"kalabalik{seed}")


@stage_set("parade")
def parade(m):
    ground(m, GRASS)
    horizon(m, 72, seed=5)
    church(m, V(24, 0, -62))
    P = [Proto(soldier_row, asker, i) for i in range(3)]
    r = np.random.default_rng(9)
    for j in range(11):
        for i in range(-5, 6):
            P[(i + j) % 3].put(m, V(i * 1.85 + .9 * (j % 2), 0, -2.6 - j * 2.1 + r.uniform(-.1, .1)))
    meadow(m, 4, 14, 500, lambda p: p[:, 2] > 0)


@stage_set("empty")
def empty(m):
    army(m, False)


@stage_set("army")
def army(m, tanks=True):
    """Balloon tanks in rows with bare, poorly hidden shapes."""
    ground(m, GRASS)
    patch(m, FIELD, -60, -24, -60, 60)
    path(m, [V(x, 0, 16 + 1.5 * sin(x * .09)) for x in np.linspace(-70, 70, 41)], 4.2)
    horizon(m, 72, seed=5)
    church(m, V(24, 0, -58))
    cottage(m, V(14, 0, -56), -.2, 7, 3.9)
    hedge(m, V(-22, 0, 20), V(26, 0, 21), 1.5, seed=8)
    r = np.random.default_rng(3)
    for j in range(5 if tanks else 0):
        for i in range(-3, 4):
            if j == 0 and abs(i) < 2:
                continue
            p = V(i * 6.9 + 1.2 * (j % 2), 0, -8 - j * 11 + r.uniform(-.6, .6))
            MINI.put(m, p, rot(r.uniform(-.12, .12)), .92)
    meadow(m, 4, 26, 1900, lambda p: p[:, 2] > -5)


@stage_set("night")
def night(m):
    ground(m, GRASS)
    path(m, [V(2.2 * sin(z * .05), 0, z) for z in np.linspace(-80, 60, 41)], 5.0)
    horizon(m, 58, seed=7)
    cottage(m, V(-17, 0, -34), .5, 6.4, glow=True)
    cottage(m, V(13, 0, -45), -.3, 6.4, glow=True)
    hedge(m, V(5.5, 0, -26), V(6.5, 0, 14), 1.7, seed=4)
    hedge(m, V(-7.5, 0, -22), V(-6.5, 0, 12), 1.5, seed=9)
    tree(m, V(-10, 0, -8), 1.6, seed=3)
    tree(m, V(10, 0, 3), 1.5, seed=5)
    tree(m, V(9, 0, -17), 1.8, seed=6)
    meadow(m, 6, 24, 1500, lambda p: abs(p[:, 0]) > 2.9)


@stage_set("post")
def post(m):
    """German outpost: sandbags, wire, a tiny guard hut."""
    ground(m, GRASS)
    path(m, [V(0, 0, z) for z in np.linspace(-70, 50, 21)], 4)
    horizon(m, 56, seed=11)
    for j in range(3):
        for i in range(9 - j):
            puff(m, V(-3.9 + i * .98 + j * .49, .22 + j * .38, 2.5 + .04 * i), (1.02, .44, .62), "#c6aa74", CAMO if False else MAT, rot(.05 * sin(i * 3)), .55, .035, 15, 9)
    for i in range(7):
        x = -9 + i * 3
        for d in (-1, 1):
            rod(m, V(x - .5 * d, 0, -4.4), V(x + .5 * d, 1.5, -4.4), .06, "#7a5236", WOOD, .03, 7)
    a = np.linspace(0, 40 * pi, 700)
    tube(m, np.stack((-9.5 + a * .152, .95 + .42 * np.sin(a), -4.4 + .42 * np.cos(a)), 1), .014, "#3a3540", METAL, .010, 5)
    tree(m, V(-7, 0, -4), 1.5, seed=2)
    tree(m, V(8, 0, -6), 1.7, seed=7)
    hedge(m, V(-16, 0, -9), V(16, 0, -10), 1.6, seed=3)
    crate(m, V(2.75, 0, .7), .9, -.35, 6)
    puff(m, V(-2.6, .55, .4), (1.5, .10, 1.1), "#8a5f38", WOOD, eye3, .15)
    for x in (-3.2, -2.0):
        for z in (0, .8):
            rod(m, V(x, 0, z), V(x, .52, z), .05, "#8a5f38", WOOD)
    meadow(m, 8, 20, 1100, lambda p: abs(p[:, 0]) > 2.3)


def room(m, w, h, d, wall, floor=PLANK, floorcol="#a8703f", dado="#7a4f33", beams=True, k=MAT):
    x, z = np.meshgrid(np.linspace(-w / 2, w / 2, 2), np.linspace(-d / 2, d / 2 + 6, 2))
    q = np.stack((x, 0 * x, z), 2)
    m.add(q, floor, rgb(floorcol), n=np.broadcast_to(up, q.shape))
    puff(m, V(0, h / 2, -d / 2 - .1), (w, h, .2), wall, k, e=.04, ink=0)
    puff(m, V(0, .62, -d / 2 + .03), (w, 1.25, .08), dado, WOOD, e=.05, ink=.03)
    for s in (-1, 1):
        puff(m, V(s * (w / 2 + .1), h / 2, 0), (.2, h, d), wall, k, e=.04, ink=0)
        puff(m, V(s * (w / 2 - .03), .62, 0), (.08, 1.25, d), dado, WOOD, e=.05, ink=.03)
    if beams:
        for i in range(4):
            puff(m, V(0, h - .1, -d / 2 + .8 + i * 1.9), (w, .34, .36), "#6d4429", WOOD, e=.1, ink=.04)


@stage_set("studio")
def studio(m):
    """Barn turned theatre workshop."""
    room(m, 13, 7.4, 10, "#7fb0a2", floorcol="#c08a55", dado="#a5623a", k=WOOD)
    for x in (-4.8, 4.8):
        puff(m, V(x, 3.6, -4.6), (.42, 7.2, .42), "#6d4429", WOOD, e=.12)
        for d in (-1, 1):
            rod(m, V(x, 5.6, -4.6), V(x + d * 1.4, 7.1, -4.6), .13, "#6d4429", WOOD)
    decal(m, V(-4.6, 3.4, -4.85), 1.5, 1.5, 1, roll(.03), "#8a5f38")
    decal(m, V(4.55, 3.5, -4.85), 1.6, 1.6, 5, roll(-.04), "#8a5f38")
    crate(m, V(-4.7, 0, -3.5), 1.05, .35)
    crate(m, V(4.6, 0, -3.6), 1.05, -.3, 6)
    crate(m, V(-4.5, 1.26, -3.6), .8, .1, 6)
    for i, c in enumerate(("#e2463f", "#ffd24d", "#3a86d8", "#fffdf6", "#6f8a43")):
        p = V(-5.2 + .55 * i, 0, -1.9 + .3 * sin(i * 2))
        turned(m, p, [.001, .2, .22, .22, .001], [0, 0, .06, .42, .42], "#8f949c", METAL, ink=.025, n=17)
        turned(m, p, [.2, .001], [.43, .43], c, RUB, ink=0, n=17)
        tube(m, [p + V(.12, .43, .1), p + V(.15, .3, .2), p + V(.16, .16, .215)], .035, c, RUB, .01, 7)
    for x in (-3.0, 0, 3.0):
        rod(m, V(x, 7.6, -1), V(x, 6.2, -1), .02, "#2a2529", ink=.01, n=6)
        lamp(m, V(x, 5.9, -1), s=1.1)


@stage_set("radio")
def radio(m):
    room(m, 7, 5.4, 6, "#5f7d57", floor=PLANK, dado="#46603f")
    puff(m, V(0, 1.42, -1.35), (4.6, .16, 1.5), "#8a5f38", WOOD, e=.1)
    for x in (-2.1, 2.1):
        for z in (-1.95, -.75):
            rod(m, V(x, 0, z), V(x, 1.4, z), .09, "#8a5f38", WOOD)
    for x, w, h in ((-1.55, 1.25, 1.3), (1.5, 1.35, 1.45)):
        puff(m, V(x, 1.5 + h / 2, -1.6), (w, h, .8), "#4b5c3c", METAL, e=.12)
        decal(m, V(x, 1.5 + h / 2, -1.185), w * .9, h * .9, 13)
        ball(m, V(x - .3, 1.5 + h + .05, -1.5), (.07, .07, .07), "#ff5b45", GLOW, ink=.02)
        rod(m, V(x + .4, 1.5 + h, -1.6), V(x + .5, 4.6, -1.7), .022, "#2a2529", METAL, .012, 7)
    decal(m, V(-1.6, 3.95, -2.93), 1.5, 1.4, 14, eye3, "#8a5f38")
    decal(m, V(1.75, 4.05, -2.93), 1.1, 1.1, 1, roll(.05), "#8a5f38")
    rod(m, V(.15, 5.6, -1.0), V(.15, 4.55, -1.0), .018, "#2a2529", ink=.01, n=6)
    lamp(m, V(.15, 4.25, -1.0))
    turned(m, V(.95, 1.5, -.95), [.001, .15, .16, .16, .13, .13], [0, 0, .05, .30, .30, .05], "#f4efe4", MAT, ink=.02, n=17)


@stage_set("hq")
def hq(m):
    room(m, 9, 6.0, 8, "#4d8480", dado="#5a3a2a", floorcol="#8a5636")
    decal(m, V(0, 3.75, -3.93), 3.6, 3.0, 14, eye3, "#6d4429")
    for s in (-1, 1):
        puff(m, V(s * 3.3, 3.7, -3.95), (1.55, 2.5, .10), "#2b4a9a", MAT, e=.05, ink=.05)
        for q in (-.4, .4):
            puff(m, V(s * 3.3 + q, 3.7, -3.88), (.07, 2.5, .07), "#5a3a2a", WOOD, e=.1, ink=.02)
        puff(m, V(s * 3.3, 3.9, -3.88), (1.55, .07, .07), "#5a3a2a", WOOD, e=.1, ink=.02)
        for q in (-1, 1):
            a = np.linspace(0, 1, 25)
            z = -3.72 + .10 * np.sin(a * 26)
            x = s * 3.3 + q * (.62 + .55 * a)
            q0 = np.stack([np.stack((x, 0 * a + y, z), 1) for y in (2.2, 5.3)])
            m.add(q0, MAT, rgb("#a83238"), closed=False)
    puff(m, V(0, 1.55, .1), (4.7, .20, 3.0), "#7a4a2c", WOOD, e=.08, ink=.05)
    quad(m, V(0, 1.665, .1), 4.3, 2.75, tilt(-pi / 2), DECAL, 3.0)
    for x in (-2, 2):
        for z in (-1.1, 1.3):
            rod(m, V(x, 0, z), V(x, 1.5, z), .13, "#7a4a2c", WOOD, .04)
    rod(m, V(0, 6.4, .1), V(0, 5.3, .1), .02, "#2a2529", ink=.01, n=6)


@stage_set("bridge")
def bridge(m):
    ground(m, GRASS, 160, n=9, z0=-168)
    ground(m, GRASS, 160, n=9, z0=175)
    x, z = np.meshgrid(np.linspace(-150, 150, 5), np.linspace(-9, 16, 3))
    q = np.stack((x, 0 * x - 1.6, z), 2)
    m.add(q, WATER, 0, n=np.broadcast_to(up, q.shape))
    for zz, s in ((-8.2, 1), (15.2, -1)):
        puff(m, V(0, -.95, zz - s * .4), (300, 1.9, 1.2), "#a98a60", STONE, e=.03, ink=.05)
    path(m, [V(0, 0, zz) for zz in np.linspace(-90, -7.5, 9)], 5.6)
    path(m, [V(0, 0, zz) for zz in np.linspace(14.5, 80, 9)], 5.6)
    puff(m, V(0, -.12, 3.5), (6.0, .42, 25), "#c9bda2", STONE, e=.03, ink=.05)
    for s in (-1, 1):
        wall_stone(m, V(s * 3.1, .1, -9), V(s * 3.1, .1, 16), .85, "#cfc3a8")
        for zz in (-1.5, 3.5, 8.5):
            puff(m, V(s * 2.4, -1.4, zz), (1.4, 2.6, 1.3), "#bdb094", STONE, e=.1, ink=.05)
    horizon(m, 60, seed=13)
    tree(m, V(-8, 0, -13), 1.6, seed=1)
    tree(m, V(9, 0, -15), 1.7, seed=8)
    # sentry box + barrier foot on the far bank
    B = V(4.6, 0, -11)
    puff(m, B + V(0, 1.75, -.72), (1.9, 3.5, .14), "#d9473d", WOOD, e=.06)
    for s in (-1, 1):
        puff(m, B + V(s * .9, 1.75, 0), (.14, 3.5, 1.5), "#f5efe0", WOOD, e=.06)
        for j in range(4):
            puff(m, B + V(s * .985, .55 + j * .9, 0), (.03, .38, 1.5), "#d9473d", MAT, e=.06, ink=0)
    turned(m, B + up * 3.4, [1.75, .001], [0, 1.1], "#59636f", WOOD, rot(pi / 4), .05, 5)
    signpost(m, V(-4.4, 0, -10.2), 10, 1.9, 1.0, 2.2, .15)
    for zz in (-13, 18):
        hedge(m, V(-34, 0, zz), V(-7, 0, zz), 1.5, seed=3)
        hedge(m, V(9, 0, zz), V(36, 0, zz), 1.5, seed=4)


@stage_set("village")
def village(m):
    ground(m, GRASS)
    path(m, [V(1.4 * sin(z * .1), 0, z) for z in np.linspace(-50, 40, 31)], 4.6)
    horizon(m, 58, seed=17)
    cottage(m, V(-6.8, 0, -6.5), .55, 7, 3.9, glow=True)
    cottage(m, V(8.4, 0, -13), -.6, 6.4, 3.6, roof="#b04a3c", shutter="#4b8a5a", glow=True)
    church(m, V(1, 0, -34), .9)
    tree(m, V(6.4, 0, -3), 1.5, "#8bb044", seed=2)
    fence(m, V(-13, 0, .6), V(-3.4, 0, .6), 7)
    fence(m, V(3.4, 0, .6), V(12, 0, .6), 6)
    hay(m, V(10, 0, 3), 1.0)
    meadow(m, 12, 20, 1500, lambda p: abs(p[:, 0]) > 2.4)


@stage_set("mud")
def mud(m):
    ground(m, DIRT)
    horizon(m, 56, seed=19)
    r = np.random.default_rng(2)
    for i in range(40):
        a, d = r.uniform(0, 2 * pi), r.uniform(6, 26)
        ball(m, V(d * sin(a), 0, d * cos(a)), (r.uniform(.3, 1.1), .22, r.uniform(.3, .9)), "#8a6440", LEAF, rot(a), .035, 13, 7)
    for i in range(12):
        a, d = r.uniform(0, 2 * pi), r.uniform(9, 24)
        bush(m, V(d * sin(a), 0, d * cos(a)), .8, seed=i)


@stage_set("void")
def void(m):
    """Bare plaster wall for the shadow play."""
    x, z = np.meshgrid(np.linspace(-30, 30, 2), np.linspace(-6, 30, 2))
    q = np.stack((x, 0 * x, z), 2)
    m.add(q, PLANK, rgb("#7a4c30"), n=np.broadcast_to(up, q.shape))
    puff(m, V(0, 8, -6.1), (60, 18, .2), "#e8c98c", MAT, e=.03, ink=0)
