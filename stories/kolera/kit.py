"""Costumes and the pump for the Broad Street film. The rig and common props live in engine.toon."""
from dataclasses import replace
from math import cos, sin, pi
import numpy as np
from engine.core import (V, up, eye3, rot, tilt, roll, align, unit, ease, lerp, sat, lathe, normals, roundmesh)
from engine.toon import (SK, Who, who, act, stride, B, tube, bez, shape, smooth_path, wrench, bucket, lantern, mug, barrel, gaslamp,
                         pencil, candle, smoke, cloud as miasma)
from engine.toon import card as _card
from art import uv


def card(m, p, w, h, name, R=eye3, map_=0, **k):
    _card(m, p, w, h, uv, name, R, map_, **k)


snow = who("Snow", "coat", "#38479a", "#d9a441", "#3a2430", "#2d2a50", "#d4283f", hat="top", hair="receding", beard="chops")
snowb = replace(snow, hat="")
baker = who("Martha", "gown", "#c2405a", "#fff3dc", "#8a4526", "#fff0d8", "#f0c069", hat="mob", hair="bun", w=.40)
flat = who("Ned", "apron", "#4f8a86", "#8f5a34", "#6d3a22", "#8a5a34", "#e2c27a", hat="flat", hair="short", beard="stub")
wash = who("Bess", "gown", "#5b61b0", "#f3e6cf", "#e0a13c", "#a9d3c6", "#8fc4b8", hat="scarf", hair="bun", w=.37)
gent = who("Quill", "coat", "#2f7d63", "#f0c65a", "#8b8490", "#24343c", "#7b3fa0", hat="top", hair="short", beard="handle", w=.40, gear="monocle")
fat = who("Pomp", "coat", "#7a3f96", "#efe0b0", "#b8562e", "#3c2350", "#e9b13c", hat="top", hair="short", beard="walrus", w=.50, L=1.24)
thin = who("Crane", "coat", "#a8432f", "#e8d9b8", "#4a3a44", "#41262b", "#2f6f8a", hat="bowler", hair="short", beard="goat", w=.29, L=1.62)
prof = who("Prof", "coat", "#7c2b46", "#e6c469", "#ece9ef", "#2a2436", "#35608f", hair="tufts", beard="walrus", w=.42)
sci1 = who("Sage", "coat", "#2d6a78", "#e6d2a0", "#e6e2ea", "#24343c", "#a33448", hair="wig", beard="", w=.38, gear="glasses")
sci2 = who("Dome", "coat", "#54519c", "#e2b94f", "#f0ecee", "#2c2a40", "#b03a30", hair="tufts", beard="full", w=.44, L=1.28, gear="monocle")
b1 = who("Joe", "apron", "#e9ddc4", "#a5602f", "#5b2f22", "#7b4a2b", "#b9452f", hat="flat", hair="short", beard="walrus", w=.43)
b2 = who("Sam", "apron", "#cf5a37", "#7b4a2b", "#d88a34", "#3f6a72", "#ecd9a8", hat="flat", hair="short", beard="stub", w=.36)
b3 = who("Tom", "apron", "#3f7f95", "#8f5a34", "#2f2230", "#b4552f", "#ecd9a8", hat="", hair="short", beard="handle", w=.39, L=1.5)
b4 = who("Gus", "apron", "#6d8b3f", "#9a5e33", "#9a4a24", "#54402f", "#ecd9a8", hat="flat", hair="short", beard="full", w=.47, L=1.26)
b5 = who("Ike", "apron", "#d9a03a", "#70432b", "#4a2a24", "#8a3d2f", "#ecd9a8", hat="flat", hair="short", w=.34)
sick = who("Pat", "gown", "#cfd6d2", "#eef0ea", "#7a4a2c", "#d9d2c4", "#b9c4c0", skin="#cfe0cb", hair="short", w=.35)
widow = who("Ada", "gown", "#2f2b42", "#4b4560", "#6a4030", "#26223a", "#3b3654", hat="veil", hair="bun", w=.37)
kid = who("Tim", "apron", "#d9573a", "#5b6f8f", "#d08a2f", "#4a6f86", "#f0dca0", hat="flat", hair="short", size=.66)
cen = who("Smoke", "coat", "#6a5a3c", "#d6b45a", "#5a4a4a", "#3a3026", "#4f8a6a", hat="bowler", hair="short", beard="handle", w=.40)
off1 = who("Vestry", "coat", "#8d2433", "#f2d79a", "#ece9ef", "#2a2436", "#2f3d78", hair="wig", beard="walrus", w=.50, L=1.24, gear="chain")
off2 = who("Clerk", "coat", "#2c5d72", "#e6d2a0", "#3a2a30", "#2a2436", "#c98a2c", hair="short", beard="chops", w=.34, L=1.5, gear="glasses")
off3 = who("Alder", "coat", "#4d4a86", "#e2b94f", "#f0ecee", "#2c2a40", "#9a2f3c", hair="tufts", beard="handle", w=.42)
CAST = (snow, snowb, baker, flat, wash, gent, fat, thin, prof, sci1, sci2, b1, b2, b3, b4, b5, sick, widow, kid, cen, off1, off2, off3)

# ---------------------------------------------------------------- props
def handle_path(P, R, a=0., n=17):
    """The pump lever, pivoting at the collar. a lifts the grip."""
    q = smooth_path([(0, 0, 0), (.22, .10, 0), (.52, .12, 0), (.80, -.10, 0), (.93, -.50, 0), (.98, -.98, 0), (1.10, -1.10, 0)], n)
    return P + (R @ roll(a) @ q.T).T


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
