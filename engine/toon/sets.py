"""Room and curtain blocks. Stack several stages 200 units apart in height so no stage sees another."""
from math import pi

import numpy as np

from ..core import V, eye3
from .draw import B, tube

HIDDEN = 120                     # add to a material to keep it out of the sun shadow


def room(m, o, w=12., d=10., h=8., wall=(96, 0), floor=(93, .5), dado=2.6, windows=True, front=True):
    """Painted interior centred on o, floor at o.y. The left wall holds tall windows that light the floor.
    front=False leaves the +Z side open for a facade or a camera."""
    o = np.asarray(o, float)
    if windows and h < 5:
        raise ValueError("A room with windows needs h >= 5")
    B(m, o + V(0, -.15, 0), (w, .3, d), *floor)
    for s in (-1, 1) if front else (-1,):
        B(m, o + V(0, h / 2 + .3, s * (d / 2 + .15)), (w, h + .6, .3), *wall)
        B(m, o + V(0, dado / 2, s * (d / 2 - .02)), (w, dado, .16), 103)
        B(m, o + V(0, dado, s * (d / 2 - .08)), (w, .16, .26), 80, 6)
    B(m, o + V(w / 2 + .15, h / 2, 0), (.3, h, d), *wall)
    B(m, o + V(w / 2 - .02, dado / 2, 0), (.16, dado, d), 103)
    B(m, o + V(w / 2 - .08, dado, 0), (.26, .16, d), 80, 6)
    x = -w / 2 - .15
    if windows:
        step = d / 3
        B(m, o + V(x, .7, 0), (.3, 1.4, d), *wall)
        B(m, o + V(x, h + 1.2, 0), (.3, 5.6, d), *wall)
        for i in range(4):
            B(m, o + V(x, h / 2, -d / 2 + i * step), (.3, h, step * .46), *wall)
        for i in range(3):
            z = -d / 2 + (i + .5) * step
            B(m, o + V(x - .1, h / 2, z), (.05, h, step * .6), 94 + HIDDEN, 1.)
            for a in (-.13, .13):
                B(m, o + V(x, h / 2, z + a * step), (.12, h, .09), 80, 3)
            for y in np.linspace(1.4, h - 1.6, 4)[1:]:
                B(m, o + V(x, y, z), (.12, .09, step * .56), 80, 3)
    else:
        B(m, o + V(x, h / 2, 0), (.3, h, d), *wall)
    for i in range(5):
        B(m, o + V(0, h - .1, -d / 2 + (i + .5) * d / 5), (w, .5, .4), 93 + HIDDEN, .75)
    B(m, o + V(0, h + .2, 0), (w, .2, d), 93 + HIDDEN, .5)


def curtain(m, p, w, h, t, k=80, c=16, R=eye3, open=0.):
    """Two hanging cloths with folds, p at floor centre. open=1 parts them. A camera may pass straight through."""
    p = np.asarray(p, float)
    for s in (-1, 1):
        u, v = np.meshgrid(np.linspace(0, 1, 49), np.linspace(0, 1, 9))
        width = w / 2 * (1 - .78 * open)
        x = s * (w / 2 - width * (1 - u))
        z = .10 * np.sin(u * 9 * 2 * pi) * (1.1 - .3 * v) + .05 * np.sin(t * 1.7 + u * 5) * (1 - v)
        m.add(np.stack((x, v * h, z), 2)[:, ::s] @ R.T + p, k, c, closed=False)
    tube(m, [p + R @ V(-w / 2 - .2, h, 0), p + R @ V(w / 2 + .2, h, 0)], .07, 80, 2)
