"""Small drawing helpers shared by the toon cast and props."""
from math import cos, pi, sin

import numpy as np

from ..core import V, eye3, lerp, normals, up, unit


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
    if k == 7:                                             # cloth pattern runs along the sleeve and moves with it
        u[:, :, 0] = np.linspace(0, 2 * pi, n) * .10
        u[:, :, 1] = np.linspace(0, 1, len(q))[:, None] * np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
    m.add(q, k, c, n=nn, uv=u)


def bez(a, b, c, n=13):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c

def card(m, p, w, h, uv, name="", R=eye3, map_=0, sub=1, rect=(0, 0, 1, 1), k=95, bend=None):
    """Picture from Scene(art=...) on a plane facing local +Z. uv(name, u, v) gives atlas coordinates."""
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



def smooth_path(pts, n=17):
    from scipy.interpolate import CubicSpline
    pts = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return CubicSpline(s, pts)(np.linspace(0, s[-1], n))
