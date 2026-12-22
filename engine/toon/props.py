"""Inked props and simple sets for engine/toon/toon.glsl. Material 80 takes a colour from TONES."""
from math import cos, pi, sin

import numpy as np

from ..core import V, eye3, lathe, rot, roll, tilt, unit, up
from .draw import B, bez, shape, tube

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

def cloud(m, c, size, t, n=46, a=.42, kind=4, r=1., seed=1):
    g = np.random.default_rng(seed).random((5, n))
    sz = np.asarray(size, float)
    q = (g[:3].T - .5) * sz
    q[:, 0] = (q[:, 0] + t * .35 * (0.4 + g[3]) + sz[0] / 2) % sz[0] - sz[0] / 2
    q[:, 1] += .18 * np.sin(t * .9 + g[4] * 9)
    edge = 1 - np.abs(q[:, 0]) / (sz[0] / 2)
    m.air.emit(np.asarray(c) + q, r * (.55 + .75 * g[3]), a * np.minimum(1, edge * 3) * (.5 + .5 * g[4]), kind, g[4])
