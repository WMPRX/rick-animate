"""Changes between shots. Times are scene seconds, durations are frames of 1/30 s, whatever the film's own rate."""
from dataclasses import dataclass

import cv2 as cv
import numpy as np

from .core import ease

KINDS = dict(dissolve=7, burst=2, stencil=3, flash=4)


@dataclass(frozen=True)
class Transition:
    """dissolve blends the two shots around the cut nearest `at`. burst, stencil and flash start on `at`.

    burst: radial comic rays for one or two frames, colours swap on the second. centre is a fraction of the picture.
    stencil: the live picture as a two-colour print. flash: paper white falling away."""

    kind: str
    at: float
    frames: int = 0
    paper: str = "#fbf8ea"
    ink: str = "#16296b"
    centre: tuple = (.5, .42)

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"Unknown transition {self.kind!r}. Use {', '.join(KINDS)}")
        if not self.frames:
            object.__setattr__(self, "frames", KINDS[self.kind])
        if self.at < 0 or not 1 <= self.frames <= 30:
            raise ValueError("Use a nonnegative time and 1 to 30 frames")
        for colour in (self.paper, self.ink):
            _bgr(colour)


def _bgr(text):
    if len(text) != 7 or text[0] != "#":
        raise ValueError(f"Expected #rrggbb, got {text!r}")
    return np.array([int(text[i : i + 2], 16) for i in (5, 3, 1)], float)


def rays(w, h, centre, paper, ink, seed=0):
    """Tapered rays from the edge towards the centre, antialiased by supersampling."""
    k = 2
    im = np.empty((h * k, w * k, 3), np.uint8)
    im[:] = paper
    c = np.array([centre[0] * w, centre[1] * h]) * k
    far = np.hypot(w, h) * k
    rng = np.random.default_rng(seed)
    n = 46
    for i in range(n):
        a = (i + rng.uniform(-.3, .3)) * 2 * np.pi / n
        half = rng.uniform(.018, .046)
        tip = c + rng.uniform(.17, .34) * h * k * np.array([np.cos(a), np.sin(a)])
        side = [c + far * np.array([np.cos(a + s * half), np.sin(a + s * half)]) for s in (-1, 1)]
        cv.fillPoly(im, [np.round([tip, *side]).astype(np.int32)], [float(x) for x in ink], cv.LINE_AA)
    return cv.resize(im, (w, h), interpolation=cv.INTER_AREA)


def _length(scene, tr):
    return tr.frames * scene.fps // 30


def boundary(scene, tr):
    """Frame number of the cut a dissolve belongs to."""
    cuts = [round(s.start * scene.fps) for s in scene.shots[1:]]
    if not cuts:
        raise ValueError("A dissolve needs a cut between two shots")
    cut = min(cuts, key=lambda c: abs(c - tr.at * scene.fps))
    if abs(cut - tr.at * scene.fps) > scene.fps / 15:
        raise ValueError(f"No cut within two frames of the dissolve at {tr.at:g} s")
    return cut


def apply(scene, f, frame, picture):
    """picture(shot) draws the same frame number through another shot."""
    h, w = frame.shape[:2]
    for tr in scene.transitions:
        frames = _length(scene, tr)
        if tr.kind == "dissolve":
            cut = boundary(scene, tr)
            first = cut - frames // 2
            if first <= f < first + frames:
                x = ease(0, 1, (f - first + 1) / (frames + 1))
                i = next(j for j, s in enumerate(scene.shots) if round(s.start * scene.fps) == cut)
                other = picture(scene.shots[i if f < cut else i - 1])
                x = x if f < cut else 1 - x
                frame = cv.addWeighted(frame, 1 - x, other, x, 0)
            continue
        i = f - round(tr.at * scene.fps)
        if not 0 <= i < frames:
            continue
        i, whole = i * 30 // scene.fps, i * 30 / scene.fps   # colour swaps stay on 1/30 s
        paper, ink = _bgr(tr.paper), _bgr(tr.ink)
        if tr.kind == "burst":
            frame = rays(w, h, tr.centre, *((ink, paper) if i % 2 else (paper, ink)), seed=i // 2)
        elif tr.kind == "stencil":
            grey = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
            on = cv.GaussianBlur(grey, (0, 0), w / 700)
            on = np.clip((on - np.percentile(on, 58)) / 10 + .5, 0, 1)[..., None]
            frame = np.rint(ink + (paper - ink) * on).astype(np.uint8)
        else:
            x = .92 * (1 - whole / tr.frames) ** 1.5
            frame = np.rint(frame * (1 - x) + paper * x).astype(np.uint8)
    return frame
