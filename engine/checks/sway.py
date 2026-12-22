"""Find heads that keep drifting back and forth without ever coming to rest."""
import numpy as np
from scipy.spatial.transform import Rotation

SIGNALS = ("nod", "turn", "tilt", "x", "y", "z")


def follow(tracks, frame, heads):
    """Add one frame of mesh.heads to tracks. Crowds that share a spec are told apart by drawing order."""
    seen = {}
    for name, head, H, stepping in heads:
        k = seen[name] = seen.get(name, 0) + 1
        tracks.setdefault((name, k), []).append((frame, head, H, stepping))


def swaying(track, fps, turns=2):
    """List (signal, travel, period) for slow endless motion: it reverses, never rests and takes over a second per cycle.

    A glance or nod that settles has still frames and a laugh is quicker, so neither is reported. Walkers are skipped.
    Travel is in degrees for nod, turn and tilt and in head widths for x, y and z."""
    f = np.array([row[0] for row in track])
    if len(f) < .5 * fps or np.any(np.diff(f) != 1) or any(row[3] for row in track):
        return []
    H = np.array([row[2] for row in track])
    x = np.column_stack((np.rad2deg(Rotation.from_matrix(H[0].T @ H).as_rotvec()), [row[1] for row in track]))
    v = np.diff(x, axis=0) * fps
    found = []
    for i, name in enumerate(SIGNALS):
        travel, speed = np.ptp(x[:, i]), np.abs(v[:, i])
        if travel < (.4 if i < 3 else .012):
            continue
        moving = speed > .05 * speed.max()
        sign = np.sign(v[moving, i])
        rate = v[:, i].std() / x[:, i].std()             # angular frequency of a sine
        if moving.mean() > .9 and np.sum(np.diff(sign) != 0) >= turns and rate < 6.5:
            found.append((name, round(float(travel), 3), round(float(2 * np.pi / rate), 2)))
    return found
