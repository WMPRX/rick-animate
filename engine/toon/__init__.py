"""The house style in code: toon cast, inked props, painted sets and see-through views. See docs/style.md."""
from contextlib import contextmanager
from pathlib import Path

import numpy as np

from .atlas import Atlas, counter
from .cast import SK, Who, act, stride, who
from .draw import B, bez, card, shape, smooth_path, tube
from .props import barrel, bucket, candle, cloud, gaslamp, lantern, mug, pencil, smoke, wrench
from .sets import curtain, room

XRAY = 110
TONES = {name: i for i, name in enumerate(
    "iron teal brass cream red wood bark stone wine turquoise purple gold navy sky olive parchment black white orange mint "
    "copper glow alarm pink murk sand umber steel".split())}


def shader(extra=""):
    """GLSL for Scene(shader=...). extra is pasted into paint(): set c for lit surfaces, or set col and return."""
    return (Path(__file__).parent / "toon.glsl").read_text(encoding="utf-8").replace("\n    //#extra\n", "\n" + extra + "\n")


def look(m, mist=(0, 0, 0, 0), grade=(1, 1, 1, 0), lamp=(0, 0, 0, 0), ink=2.2, fabric=0.):
    """Per-shot finish. Call it first in animate(). mist and grade are RGB plus strength, lamp is a position plus strength.
    fabric (0 to 1) adds woven cloth, brush marks and grain to every surface."""
    m.uniforms.update(mist=tuple(mist), grade=tuple(grade), lamp=tuple(lamp), inkLines=float(ink), fabric=float(fabric))


@contextmanager
def xray(m):
    """Everything drawn inside becomes a glowing see-through body. Draw what it hides before or after, as usual."""
    first = len(m.v)
    yield m
    edges = []
    for v in m.v[first:]:
        shell = v[:, 9] == 3
        v[shell, 9] = XRAY + 1               # outline shells are dropped by the shader
        v[~shell, 9], v[~shell, 10] = XRAY, 0
        if len(v) == 24:                     # boxes have no curved rim, so give them glowing edges
            for q in v[:, :3].reshape(6, 4, 3).astype(float):
                edges += [(q[a], q[b]) for a, b in ((0, 1), (0, 2), (1, 3), (2, 3))]
    for a, b in edges:
        if np.linalg.norm(b - a) > 1e-6:
            m.rod(a, b, .012, XRAY, 1, 5)
