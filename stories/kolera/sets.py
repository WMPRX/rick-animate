"""Seven stages, stacked far apart in height so that no stage sees another."""
from math import cos, sin, pi
import numpy as np
from engine.core import V, up, eye3, rot, tilt, roll, lerp, lathe
from engine.lighting import SUNS
from kit import B, tube, bez, card, shape, pump, barrel, gaslamp, bucket
from art import deaths

SUNS.update(kizil=((.52, .33, -.79), .92, .10), kizil2=((-.66, .40, .63), .86, .06), gun=((-.60, .62, .50), .20, 0.),
            pus=((-.55, .60, .58), .12, .12), gece=((.50, .66, .52), 0., .84), salon=((-.80, .52, .30), .42, 0.),
            meclis=((-.78, .50, -.38), .50, .0), oda=((-.62, .55, .36), 0., .60), buz=((-.62, .55, .36), 0., .95),
            bira=((-.62, .52, .58), .72, 0.), harita=((-.62, .62, .48), .30, 0.), kesit=((-.45, .70, .56), .30, 0.))
HALL, STUDY, BREW, CUT, TAB, MAP, FACE = (V(0, -200. * i, 0) for i in range(1, 8))
PUMP = V(2.7, .16, -2.4)
PYAW = -.42
MW = 12.


def window(m, P, R, w=1.35, h=2.1, lit=0, shutters=None, trim=3):
    q = lambda x, y, z: P + R @ V(x, y, z)
    B(m, q(0, 0, .03), (w + .26, h + .26, .16), 80, trim, R)
    B(m, q(0, 0, .09), (w, h, .08), 94, lit, R)
    B(m, q(0, 0, .15), (.07, h, .05), 80, trim, R)
    B(m, q(0, .02, .16), (w, .10, .06), 80, trim, R)
    for y in (-.27, .28):
        B(m, q(0, y * h, .145), (w, .045, .04), 80, trim, R)
    B(m, q(0, -h / 2 - .19, .17), (w + .5, .15, .42), 80, 7, R)
    B(m, q(0, h / 2 + .25, .08), (w + .48, .26, .22), 80, 25, R)
    if shutters is not None:
        for d in (-1, 1):
            c = q(d * w * .92, 0, .12)
            B(m, c, (w * .5, h + .1, .08), 80, shutters, R)
            for y in range(-3, 4):
                B(m, c + R @ V(0, y * h / 7.4, .05), (w * .36, .05, .05), 80, 16, R)


def door(m, P, R, c=4, h=3.7, w=1.7, light=1):
    q = lambda x, y, z: P + R @ V(x, y, z)
    B(m, q(0, h / 2 + .24, .05), (w + .55, h + .75, .26), 80, 3, R)
    B(m, q(0, h / 2, .16), (w, h, .12), 80, c, R)
    for x in (-.24, .24):
        for y, a in ((.25, .32), (.66, .34)):
            B(m, q(x * w, y * h, .235), (w * .34, a * h, .05), 80, c, R)
    B(m, q(0, h + .20, .19), (w, .42, .08), 94, light, R)
    m.ball(q(w * .36, h * .47, .30), .075, 80, 2)
    m.ball(q(0, h * .62, .29), (.11, .13, .06), 80, 2, R)
    for d in (-1, 1):
        B(m, q(d * (w / 2 + .42), h / 2 + .1, .22), (.26, h + .3, .32), 80, 25, R)
    B(m, q(0, h + .80, .30), (w + 1.45, .24, .72), 80, 25, R)
    B(m, q(0, .02, .52), (w + .9, .20, .9), 80, 7, R)


def house(m, P, yaw, w, h, seed, c=0, shop=None, dcol=4, detail=True, d=6., lit=.35, shut=None):
    r = np.random.default_rng(seed); R = rot(yaw)
    q = lambda x, y, z: P + R @ V(x, y, z)
    B(m, q(0, h / 2 - .2, -d / 2), (w, h + .4, d), 91, c, R)
    B(m, q(0, h + .05, .06), (w + .15, .42, .34), 80, 25, R)
    B(m, q(0, h + .32, .14), (w + .28, .16, .54), 80, 7, R)
    hh = 1.7 + .5 * r.random()                                   # slate roof
    for s in (-1, 1):
        a = s * np.arctan2(hh, d / 2)
        B(m, q(0, h + .30 + hh / 2, -d / 2 + s * d / 4), (w + .1, .16, np.hypot(hh, d / 2) + .3), 100, 0, R @ tilt(a))
    for s in (-1, 1):
        x = s * (w / 2 - .55)
        B(m, q(x, h + 1.75, -d * .5), (.9, 3.4, 1.7), 91, 2, R)
        B(m, q(x, h + 3.5, -d * .5), (1.1, .2, 1.9), 80, 7, R)
        for z in (-.5, 0, .5):
            shape(m, q(x, h + 3.55, -d * .5 + z), [.13, .17, .15, .17, .02], [0, .06, .55, .66, .66], 80, 20, n=9)
    if not detail:
        for x in np.linspace(-w / 2 + 1.1, w / 2 - 1.1, 3):
            for y in np.arange(2., h - 1, 3.):
                B(m, q(x, y, .03), (1.1, 1.7, .1), 94, float(r.random() < lit), R)
        return
    n = 3 if w > 5.4 else 2
    xs = np.linspace(-w / 2 + 1.25, w / 2 - 1.25, n)
    fl = 4.75
    y = fl + 1.55
    while y + 1.3 < h:
        for x in xs:
            window(m, q(x, y, 0), R, 1.25, 2.0, float(r.random() < lit), shut)
        y += 3.05
    B(m, q(0, fl + .03, .10), (w + .06, .24, .36), 80, 25, R)
    if shop:
        B(m, q(0, 2.1, .16), (w - .3, 4.2, .3), 80, dcol, R)
        card(m, q(0, 4.12, .42), w - .7, (w - .7) * .175, shop, R)
        B(m, q(0, 4.12, .34), (w - .5, 1.02, .12), 80, 6, R)
        for x in (-w * .235, w * .235):
            B(m, q(x, 2.18, .33), (w * .36, 2.3, .1), 94, 1., R)
            for u in (-.5, 0, .5):
                B(m, q(x + u * w * .36, 2.18, .40), (.08, 2.35, .08), 80, 3, R)
            for u in (1.03, 2.45, 3.33):
                B(m, q(x, u, .40), (w * .37, .08, .1), 80, 3, R)
        B(m, q(0, 1.65, .33), (w * .15, 3.2, .12), 80, 6, R)
        B(m, q(0, 4.85, .85), (w - .2, .07, 1.5), 80, 4 if c else 12, R @ tilt(.42))
    else:
        s = -1 if r.random() < .5 else 1
        door(m, q(s * xs[-1] if n > 2 else s * xs[-1], 0, .02), R, dcol)
        for x in xs:
            if abs(x - s * xs[-1]) > .6:
                window(m, q(x, 2.65, 0), R, 1.25, 2.0, float(r.random() < lit + .15), shut)


def street(m):
    B(m, V(0, -.25, -14), (9.4, .5, 66), 90)
    for s in (-1, 1):
        B(m, V(s * 5.55, -.17, -14), (1.7, .66, 66), 104)
        B(m, V(s * 4.72, -.15, -14), (.18, .66, 66), 80, 7)
    B(m, V(0, -.6, -14), (300, .5, 300), 80, 12)
    cols, z = (0, 1, 3, 2, 4, 0), 13.
    shops = {1: "s0", 4: "s1"}
    dc = (4, 9, 12, 1, 8, 9, 4, 1)
    for i in range(9):                                          # left terrace
        w = (6.2, 6.8, 5.8, 6.6)[i % 4]
        house(m, V(-6.4, .16, z - w / 2), pi / 2, w, (11.2, 9.6, 12.6, 10.4, 11.8)[i % 5], i, cols[i % 6], shops.get(i), dc[i % 8])
        z -= w
    z = 13.
    for i, w in enumerate((6.4, 5.8, 5.6)):                       # right terrace
        house(m, V(6.4, .16, z - w / 2), -pi / 2, w, (10.6, 12.2, 10.0)[i], 30 + i, (3, 0, 4)[i], {1: "s2"}.get(i), dc[i + 2])
        z -= w
    # The brewery stands right beside the pump.
    P, R, w, h = V(6.4, .16, z - 6.), rot(-pi / 2), 12., 11.
    q = lambda x, y, zz: P + R @ V(x, y, zz)
    B(m, q(0, h / 2, -4), (w, h, 8), 91, 1, R)
    for y in (4.9, h + .1):
        B(m, q(0, y, .1), (w + .2, .36, .5), 80, 25, R)
    card(m, q(0, 6.75, .30), 10.4, 2.6, "brew", R); B(m, q(0, 6.75, .16), (10.9, 3.0, .2), 80, 2, R)
    for x in (-4.4, -1.5, 1.5, 4.4):
        window(m, q(x, 9.4, 0), R, 1.5, 1.7, 1.)
    B(m, q(-.6, 2.2, .06), (4.2, 4.4, .3), 80, 25, R)
    for d in (-1, 1):
        B(m, q(-.6 + d * .92, 2.05, .2), (1.78, 4.0, .16), 93, .25, R)
        for y in (1., 3.2):
            B(m, q(-.6 + d * .92, y, .30), (1.6, .16, .06), 80, 0, R)
    for x in (-4.3, 3.9):
        window(m, q(x, 2.7, 0), R, 1.6, 2.2, 1.)
    for x, zz in ((2.4, .95), (3.4, .8), (4.5, 1.0), (-3.6, .9)):
        barrel(m, q(x, 0, zz))
    barrel(m, q(2.95, 1.25, .9))
    for s in (-1, 1):
        shape(m, q(s * 3, h + .4, -4), [1., .8, .7, .82, .82, .1], [0, 1, 7, 7.3, 7.6, 7.6], 91, 1, n=21)
    z -= 12.
    for i, w in enumerate((6.2, 5.6, 6.6, 5.8)):
        house(m, V(6.4, .16, z - w / 2), -pi / 2, w, (12., 9.8, 11.5, 10.8)[i], 50 + i, cols[i + 1], None, dc[i])
        z -= w
    for x in (-14, -7, 0, 7, 14):                                 # ends of the street
        house(m, V(x, .16, -47), 0, 7, 10.5 + 2 * sin(x), 70 + int(x), int(abs(x)) % 4, None, 9)
        house(m, V(x, .16, 22), pi, 7, 11 + 2 * cos(x), 90 + int(x), int(abs(x)) % 4, None, 4)
    r = np.random.default_rng(5)
    for s in (-1, 1):                                             # roofs beyond, for the aerial shot
        for row in range(6):
            for j in range(10):
                x = s * (19.5 + row * 13.5 + (3 if j % 2 else 0) * .3)
                house(m, V(x, 0, 24 - j * 11.5), s * -pi / 2 * (1 if row % 2 else -1), 10.4, r.uniform(8, 13.5), 200 + row * 20 + j, int(r.integers(5)), None, 4, False, 7.5, .3)
    for j in range(9):
        for row in range(3):
            house(m, V(-48 + 12 * j, 0, -62 - 14 * row), 0, 11, r.uniform(9, 15), 400 + j + row * 20, int(r.integers(5)), None, 4, False, 8, .3)
    D = V(-9, 0, -118)                                            # a cathedral dome on the skyline
    B(m, D + V(0, 10, 0), (34, 22, 20), 92)
    shape(m, D, [10, 10, 9.2, 9.2, 9.8, 9.8, 9.6, 8.6, 6.4, 3.4, 1.4, 1.4, 1.7, .6, .1, .1], [20, 26, 26, 34, 34, 35.5, 37, 41, 45, 48, 49, 52, 52.2, 54, 55, 59], 80, 27, n=33)
    for d in (-1, 1):
        shape(m, D + V(14 * d, 0, 8), [2.6, 2.6, 3, 2, 1.4, .1], [18, 31, 31.4, 33, 36, 40], 80, 27, n=13)
    for z in (6, -9, -24, -38):
        gaslamp(m, V(-5.0, .16, z))
    for z in (9, -22, -36):
        gaslamp(m, V(5.0, .16, z))
    for i, (x, z) in enumerate(((-6.12, 1.6), (-6.12, -13), (6.12, 10.6))):
        card(m, V(x, 3.2, z), 1.35, 1.9, "poster", rot(-np.sign(x) * pi / 2))
    card(m, V(-6.05, 5.35, -4.2), 3.0, .75, "street", rot(pi / 2))
    B(m, V(-6.12, 5.35, -4.2), (.1, .9, 3.15), 80, 6)
    for x, z, a in ((-3.9, 3.4, .3), (-4.1, 2.5, 1.1), (4.0, -17, .4), (-4.0, -11.4, 2.)):
        B(m, V(x, .42, z), (.95, .82, .8), 93, .5, rot(a))
    m.ball(V(-3.9, .38, 1.4), (.72, .45, .62), 80, 26); m.ball(V(-4.3, .30, .7), (.5, .38, .5), 80, 14)


def panel_room(m, o, w, d, h, wall, floor, win=True, dado=3.2, dado_k=103):
    B(m, o + V(0, -.15, 0), (w, .3, d), floor)
    for s in (-1, 1):
        B(m, o + V(0, h / 2 + .3, s * (d / 2 + .15)), (w, h + .6, .3), *wall)
        B(m, o + V(0, dado / 2, s * (d / 2 - .02)), (w, dado, .16), dado_k)
        B(m, o + V(0, dado, s * (d / 2 - .08)), (w, .16, .26), 80, 6)
    B(m, o + V(w / 2 + .15, h / 2, 0), (.3, h, d), *wall)
    B(m, o + V(w / 2 - .02, dado / 2, 0), (.16, dado, d), dado_k)
    B(m, o + V(w / 2 - .08, dado, 0), (.26, .16, d), 80, 6)
    if win:                                                       # tall windows that throw light on the floor
        x = -w / 2 - .15; n = 3; step = d / n
        B(m, o + V(x, .7, 0), (.3, 1.4, d), *wall); B(m, o + V(x, h - .8 + 2, 0), (.3, 1.6 + 4, d), *wall)
        for i in range(n + 1):
            B(m, o + V(x, h / 2, -d / 2 + i * step), (.3, h, step * .46), *wall)
        for i in range(n):
            z = -d / 2 + (i + .5) * step
            B(m, o + V(x - .1, h / 2, z), (.05, h, step * .6), 214, 1.)
            for a in (-.13, .13):
                B(m, o + V(x, h / 2, z + a * step), (.12, h, .09), 80, 3)
            for y in (2.6, 4., 5.4):
                B(m, o + V(x, y, z), (.12, .09, step * .56), 80, 3)
    else:
        B(m, o + V(-w / 2 - .15, h / 2, 0), (.3, h, d), *wall)
    for i in range(5):
        B(m, o + V(0, h - .1, -d / 2 + (i + .5) * d / 5), (w, .5, .4), 213, .75)
    B(m, o + V(0, h + .2, 0), (w, .2, d), 213, .5)


def hall(m):
    o = HALL
    panel_room(m, o, 15, 15, 8.6, (96, 1), 97)
    B(m, o + V(0, 4.35, -7.28), (7.1, 5.3, .2), 80, 5)
    card(m, o + V(0, 4.35, -7.15), 6.6, 4.8, "board")
    B(m, o + V(0, 1.72, -7.05), (6.8, .12, .4), 80, 5)
    B(m, o + V(0, .16, -5.6), (9, .32, 3.4), 93, .5)
    for i, x in enumerate((-4.6, 0, 4.6)):                        # portraits face the council table
        card(m, o + V(x, 5.45, 7.2), 2.0, 2.5, f"p{i}", rot(pi))
    for d in (-1, 1):
        for y in (0,):
            B(m, o + V(d * 6.4, 2.1, -6.6), (1.4, 4.2, .9), 80, 6)
            card(m, o + V(d * 6.4, 2.5, -6.13), 1.2, 2.6, "books", rect=(0, 0, .5, 1))
    # council table and chairs
    T = o + V(0, 0, 3.0)
    B(m, T + V(0, 1.42, 0), (8.2, .18, 2.7), 93, .5); B(m, T + V(0, 1.24, 0), (7.8, .22, 2.3), 80, 6)
    for x in (-3.6, 3.6):
        for z in (-.95, .95):
            shape(m, T + V(x, 0, z), [.16, .10, .17, .12, .18, .18], [0, .3, .6, .9, 1.15, 1.25], 80, 6, n=11)
    B(m, T + V(0, .72, -1.0), (7.0, 1.0, .1), 103)


def study(m):
    o = STUDY
    panel_room(m, o, 11, 12, 7.2, (96, 0), 93, False, 2.4)
    card(m, o + V(0, .02, .9), 6.4, 3.4, "rug", tilt(-pi / 2))
    # night window
    P = o + V(-2.8, 4.1, -5.98)
    window(m, P, eye3, 2.3, 3.3, 0., None, 3)
    m.ball(P + V(.45, .75, .10), (.40, .40, .03), 80, 21, n=25)
    for d in (-1, 1):
        for j in range(3):
            shape(m, P + V(d * (1.35 + .22 * j), -2.0, .28), [.16, .14, .15, .10], [0, 1.4, 2.9, 4.3], 80, 8, n=11)
    tube(m, [P + V(-2.2, 2.3, .3), P + V(2.2, 2.3, .3)], .07, 80, 2)
    B(m, o + V(2.6, 2.6, -5.7), (3.6, 5.2, .8), 80, 6)
    for y in (1.35, 3.3):
        card(m, o + V(2.6, y + .1, -5.26), 3.2, 1.75, "books")
    m.ball(o + V(1.6, 5.55, -5.6), (.42, .42, .42), 80, 27); shape(m, o + V(1.6, 5.2, -5.6), [.3, .1, .06], [0, .05, .2], 80, 2)
    card(m, o + V(5.32, 4.6, .4), 1.7, 2.1, "p2", rot(-pi / 2))
    desk(m, o)


DESK = V(0, 1.42, .2)
def desk(m, o):
    B(m, o + V(0, 1.32, .2), (4.7, .18, 2.7), 93, .5)
    B(m, o + V(0, 1.18, .2), (4.4, .16, 2.4), 80, 6)
    for x in (-1.95, 1.95):
        B(m, o + V(x, .6, .2), (.62, 1.2, 2.1), 80, 5)
        for y in (.32, .72):
            B(m, o + V(x, y, 1.27), (.5, .34, .06), 80, 6); m.ball(o + V(x, y, 1.33), .05, 80, 2)
    card(m, o + V(0, 1.425, .2), 2.3, 2.3, "map", tilt(-pi / 2), 1.)
    card(m, o + V(1.65, 1.42, .75), .62, .78, "letter", rot(.35) @ tilt(-pi / 2))
    card(m, o + V(-1.7, 1.42, .85), .62, .78, "letter", rot(-.5) @ tilt(-pi / 2))
    B(m, o + V(-1.75, 1.52, -.55), (.75, .16, .55), 80, 8, rot(.2)); B(m, o + V(-1.72, 1.67, -.55), (.68, .14, .5), 80, 11, rot(-.15))
    shape(m, o + V(1.35, 1.41, -.55), [.12, .13, .10, .06, .07], [0, .1, .17, .2, .25], 80, 12, n=13)


WELL = V(3.6, 0, -.6)
def brewery(m):
    o = BREW
    B(m, o + V(0, -.15, 0), (18, .3, 14), 90)
    B(m, o + V(0, 4.5, -5.1), (18, 9, .3), 91, 1)
    B(m, o + V(8.9, 4.5, 0), (.3, 9, 14), 91, 1)
    for z in (-4.6, -1.6, 1.4):
        B(m, o + V(-8.9, 4.5, z), (.3, 9, 1.5), 91, 1)
    B(m, o + V(-8.9, .9, 0), (.3, 1.8, 14), 91, 1); B(m, o + V(-8.9, 9, 0), (.3, 5, 14), 91, 1)
    B(m, o + V(-9.05, 4.2, 0), (.05, 6, 14), 214, 1.)
    for i in range(6):
        B(m, o + V(0, 8.2, -5 + 2 * i), (18, .45, .4), 213, .75)
    B(m, o + V(0, 8.8, 0), (18, .2, 14), 213, .5)
    for x in (-6.2, -2.6, 5.9):
        for y in (0, 1):
            B(m, o + V(x + 1.8, 4., -4.7), (.4, 8, .4), 93, .25)
    for i, x in enumerate((-6.0, -2.3)):                          # copper vats
        shape(m, o + V(x, 0, -3.3), [1.55, 1.6, 1.62, 1.62, 1.5, 1.0, .5, .42, .42, .05], [.5, .6, .7, 3.4, 3.75, 4.3, 4.65, 4.8, 5.6, 5.6], 101, 0, n=41)
        shape(m, o + V(x, 0, -3.3), [1.75, 1.75, 1.6], [0, .5, .52], 91, 2, n=31)
        tube(m, bez(o + V(x + .1, 5.5, -3.3), o + V(x + 1.6, 7.8, -3.3), o + V(x + 3.2, 6.2, -4.6), 15), .20, 80, 20, 13)
        tube(m, [o + V(x, 1.15, -1.75), o + V(x, 1.15, -1.45)], .09, 80, 2); m.ball(o + V(x, 1.28, -1.52), (.17, .035, .06), 80, 2)
    card(m, o + V(1.75, 4.25, -4.85), 3.1, 3.1, "zero"); B(m, o + V(1.75, 4.25, -4.93), (3.45, 3.45, .12), 80, 5)
    for i, (x, y) in enumerate(((5.4, 0), (6.55, 0), (7.7, 0), (5.95, 1.0), (7.1, 1.0), (6.5, 2.0))):
        c = o + V(x, .55 + y, -3.9)
        barrel(m, c + V(0, 0, -.6), tilt(pi / 2), 1.05, 5 + (i % 3 == 1))
        m.ball(c + V(0, 0, .74), (.06, .06, .05), 80, 2)
    W = o + WELL                                                  # the brewery's own well
    shape(m, W, [1.12, 1.12, 1.16, 1.16, .86, .86], [0, .95, .96, 1.10, 1.10, .3], 92, n=33)
    shape(m, W, [.86, .01], [.62, .621], 99, 0, n=25)
    for d in (-1, 1):
        B(m, W + V(d * 1.05, 1.75, 0), (.18, 3.5, .2), 93, .25)
    tube(m, [W + V(-1.3, 2.85, 0), W + V(1.3, 2.85, 0)], .10, 80, 5)
    for s in (-1, 1):
        B(m, W + V(0, 3.75, s * .52), (2.9, .10, 1.35), 93, .5, tilt(s * .62))


def section(m):
    o = CUT
    f = lambda x0, x1, y0, y1, z=0., k=98, c=0: B(m, o + V((x0 + x1) / 2, (y0 + y1) / 2, z - 1.5), (x1 - x0, y1 - y0, 3.), k, c)
    f(-14, -4.75, -14, 0); f(-3.02, .22, -14, -.0); f(1.58, 14, -14, 0); f(.22, 1.58, -14, -8.6); f(-4.75, -3.02, -14, -4.75); f(-4.75, -3.02, -.75, 0)
    B(m, o + V(0, .02, -4), (28, .14, 8), 90)
    B(m, o + V(0, .1, -7.0), (28, .3, 2.4), 104)
    # well shaft
    for x in (.22, 1.58):
        B(m, o + V(x, -4.3, .02), (.20, 8.6, .16), 91, 3)
    B(m, o + V(.9, -8.62, .02), (1.56, .2, .16), 91, 3)
    B(m, o + V(.9, -4.3, -1.3), (1.4, 8.6, .1), 91, 2)
    B(m, o + V(.9, -6.95, -.35), (1.18, 3.3, .5), 99, 2)
    tube(m, [o + V(.9, .1, -.12), o + V(.9, -7.2, -.02)], .10, 80, 0, 11)
    for y in (-1.4, -3.4, -5.4):
        tube(m, [o + V(.9, y, -.1), o + V(.9, y - .22, -.09)], .15, 80, 2, 11)
    # cesspit, its brick lining broken at the bottom right
    B(m, o + V(-3.9, -2.75, -1.2), (1.7, 4., .1), 91, 2)
    for x, y0, y1 in ((-4.75, -4.7, -.7), (-3.02, -3.9, -.7)):
        B(m, o + V(x, (y0 + y1) / 2, .02), (.22, y1 - y0, .16), 91, 4)
    B(m, o + V(-3.9, -4.72, .02), (1.9, .2, .16), 91, 4); B(m, o + V(-3.9, -.75, .02), (1.9, .2, .16), 91, 4)
    B(m, o + V(-3.88, -3.35, -.30), (1.5, 2.55, .5), 99, 1)
    tube(m, smooth([(-5.6, .1, -1.0), (-5.5, -.5, -.05), (-4.9, -1.25, .0), (-4.3, -1.35, -.05)]) + o, .15, 80, 0, 11)
    for i, x in enumerate((-10.5, -4., 2.5, 9.)):
        house(m, o + V(x, .2, -8.2), 0, 6.5, 10 + (i % 2) * 1.6, 600 + i, (0, 4, 3, 1)[i], ("s0", None, None, "s1")[i], (9, 4, 12, 1)[i])


def smooth(p):
    from kit import smooth_path
    return smooth_path(p, 19)


def plaza(m):
    o = TAB
    B(m, o + V(0, -.2, -20), (120, .4, 120), 92)
    for i, y in enumerate((.25, .7, 1.1)):
        B(m, o + V(0, y - .1, 0), (6.4 - i * .9, .48, 3.6 - i * .8), 92)
    for d in (-1, 1):
        for j in range(5):
            p = o + V(d * (6.2 + .3 * j), 0, 1 - 6.5 * j)
            shape(m, p, [.9, .9, .62, .56, .52, .8, .85], [0, .4, .55, 4, 8.4, 8.8, 9.2], 80, 25, n=17)
            B(m, p + V(0, 9.5, -.1), (2.0, .6, 2.0), 80, 25)
        B(m, o + V(d * 6.8, 10.2, -12), (2.2, .9, 30), 80, 25)
    for i in range(7):
        house(m, o + V(-36 + 12 * i, 0, -46), 0, 11, 11 + 3 * sin(i * 3), 700 + i, i % 5, None, 4, False, 8, .5)


def map_table(m):
    B(m, MAP + V(0, -.32, 0), (30, .6, 24), 93, .5)
    card(m, MAP + V(0, .005, 0), MW, MW, "map", tilt(-pi / 2), 1.)


DOORS = [(-9., 4), (0., 9), (9., 12), (18., 8)]
def facade(m):
    o = FACE
    B(m, o + V(4, -.25, 4), (60, .5, 14), 104)
    B(m, o + V(4, -.31, 14), (60, .5, 12), 90)
    for i, (x, c) in enumerate(DOORS):
        P = o + V(x, 0, 0)
        B(m, P + V(0, 7, -2.5), (9, 14.4, 5), 91, (0, 3, 1, 2)[i])
        door(m, P, eye3, c, light=0. if i == 3 else 1.)
        for y in (6.75, 10.1):
            for d in (-1, 0, 1):
                window(m, P + V(d * 2.75, y, 0), eye3, 1.35, 2.1, 1. if i != 3 else 0.)
        for d in (-1, 1):
            window(m, P + V(d * 2.75, 2.65, 0), eye3, 1.35, 2.1, 1. if i != 3 else 0.)
        B(m, P + V(0, 4.95, .1), (9, .26, .4), 80, 25)
    gaslamp(m, o + V(-4.5, 0, 2.6)); gaslamp(m, o + V(13.5, 0, 2.6))
    P = o + V(18, 0, 0)                                           # the mourning house
    card(m, P + V(0, 2.35, .32), .78, .98, "notice")


def world(m):
    for f in (street, hall, study, brewery, section, plaza, map_table, facade):
        f(m)


# -------------------------------------------------- death bars on the big map
_D = deaths()
def bar_spots():
    """Centre, yaw, stack direction, count and distance to the pump, in map-stage units."""
    out = []
    for u, v, a, n in _D:
        p = V((u - .5) * MW, 0, -(v - .5) * MW)
        out.append((p, -a, V(-sin(a), 0, cos(a)), int(n), float(np.hypot(p[0], p[2]))))
    return out
SPOTS = bar_spots()
