"""Measure the pace of any vertical video: cuts, soft changes, camera drift, captions and loudness. Nothing leaves the machine."""
import json
from collections import Counter
from pathlib import Path

import cv2 as cv
import numpy as np

from ..audio import _meter
from . import grid

W, H = 144, 256
TOP = 164                                                # picture above the caption band


def _drift(a, b):
    """Similarity move from a to b as (dx, dy, zoom) and the picture change left once that move is removed."""
    raw = float(np.abs(a.astype(int) - b).mean())
    pts = cv.goodFeaturesToTrack(a, 120, .01, 5)
    if pts is None or len(pts) < 9:
        return (0., 0., 0.), raw
    q, ok, _ = cv.calcOpticalFlowPyrLK(a, b, pts, None, winSize=(21, 21))
    ok = ok.ravel() == 1
    if ok.sum() < 9:
        return (0., 0., 0.), raw
    M, used = cv.estimateAffinePartial2D(pts[ok], q[ok], ransacReprojThreshold=2)
    if M is None:
        return (0., 0., 0.), raw
    left = float(np.abs(cv.warpAffine(a, M, (W, TOP), borderMode=cv.BORDER_REPLICATE).astype(int) - b).mean())
    if used.mean() < .35:
        return (0., 0., 0.), min(raw, left)
    c = M @ [W / 2, TOP / 2, 1]
    return (c[0] / W - .5, c[1] / TOP - .5, float(np.hypot(M[0, 0], M[1, 0])) - 1), min(raw, left)


def cuts(change):
    """Frames where the picture jumps far more than on either side. Soft changes are missed on purpose."""
    x = np.asarray(change)
    return [k for k in range(2, len(x) - 2)
            if x[k] > 7 and x[k] > 2.2 * max(x[k - 2 : k].max(), x[k + 1 : k + 3].max()) + 1.5]


def _caption(frame):
    """Baseline and width of white, dark-rimmed lettering in the lower part, as fractions of the picture."""
    h, w = frame.shape[:2]
    y0 = int(.58 * h)
    roi = frame[y0 : int(.95 * h)]
    k = max(3, round(w / 80))
    mask = (roi.min(2) > 236).astype("u1") & cv.dilate((roi.max(2) < 50).astype("u1"), np.ones((k, k), "u1"))
    _, _, s, _ = cv.connectedComponentsWithStats(mask, connectivity=8)
    s = s[1:]
    s = s[(s[:, 3] > .009 * h) & (s[:, 3] < .047 * h) & (s[:, 2] < .1 * w) & (s[:, 4] > 40 * (w / 720) ** 2)]
    if len(s) < 3:
        return None
    base = np.median(s[:, 1] + s[:, 3])
    s = s[np.abs(s[:, 1] + s[:, 3] - base) < .008 * h]
    if len(s) < 3:
        return None
    return (y0 + base) / h, ((s[:, 0] + s[:, 2]).max() - s[:, 0].min()) / w


def rhythm(path, out=None):
    path = Path(path)
    cap = cv.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {path}")
    fps = cap.get(cv.CAP_PROP_FPS) or 30
    small, tiles, text = [], [], []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        n = len(small)
        small.append(cv.cvtColor(cv.resize(frame, (W, H), interpolation=cv.INTER_AREA)[:TOP], cv.COLOR_BGR2GRAY))
        if n % 5 == 0:
            text.append(_caption(frame))
        if n == round(len(tiles) * fps / 2):
            tiles.append((f"{n / fps:.1f}", cv.resize(frame, (126, 224), interpolation=cv.INTER_AREA)))
    cap.release()
    if len(small) < 10:
        raise ValueError(f"{path} is too short to measure")
    moves, change = [(0., 0., 0.)], [0.]
    for a, b in zip(small, small[1:]):
        m, c = _drift(a, b)
        moves.append(m)
        change.append(c)
    moves = np.array(moves)
    hard = cuts(change)
    edge = [0, *hard, len(small)]
    lengths = np.diff(edge) / fps
    kinds = Counter()
    for a, b in zip(edge, edge[1:]):
        if b - a > 5:
            sec = (b - a) / fps
            x, y = np.abs(moves[a + 1 : b, :2].sum(0)) / sec
            z = (np.prod(1 + moves[a + 1 : b, 2]) - 1) / sec
            kinds["push" if z > .02 else "pull" if z < -.02 else "pan" if x > .04 else "tilt" if y > .04 else "still"] += 1
    seen = [t for t in text if t]
    try:
        lufs, peak = _meter(["-i", str(path), "-map", "0:a:0"])
    except Exception:                                    # silent or without an audio track
        lufs = peak = None
    result = dict(seconds=round(len(small) / fps, 2), hard_cuts=len(hard), cut_times=[round(k / fps, 2) for k in hard],
                  shot_median=round(float(np.median(lengths)), 2), shot_longest=round(float(lengths.max()), 2), camera=dict(kinds),
                  caption_share=round(len(seen) / len(text), 2),
                  caption_height=round(float(np.median([t[0] for t in seen])), 3) if seen else None,
                  caption_width=round(float(np.median([t[1] for t in seen])), 2) if seen else None, lufs=lufs, peak_dbtp=peak)
    out = Path(out) if out else path.parent
    out.mkdir(parents=True, exist_ok=True)
    (out / (path.stem + "-rhythm.json")).write_text(json.dumps(result, indent=1))
    grid(tiles, out / (path.stem + "-rhythm.jpg"), 16)
    for key, value in result.items():
        print(f"{key:<16} {value}")
    return result
