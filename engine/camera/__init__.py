from dataclasses import dataclass, field

import numpy as np
from scipy.spatial.transform import Rotation

from ..core import roll, smooth, unit, up
from ..lighting import SUNS


@dataclass
class Shot:
    name: str
    start: float
    keys: list
    light: str = "noon"
    shadow: tuple = ((0, 0, 0), 24)
    sd: float = 0.145
    fast: tuple = ()
    rush: tuple = ()
    rim: float = 1.0
    caption: float = 0.696
    rocking: bool = False  # swimming, shovelling or pulling: the sway check accepts it here
    spline: object = field(init=False, repr=False)

    def __post_init__(self):
        if self.light not in SUNS or self.shadow[1] <= 0 or self.sd <= 0:
            raise ValueError(f"{self.name}: invalid light, shadow size or smoothing")
        if not 0.1 <= self.caption <= 0.9:
            raise ValueError(f"{self.name}: keep the caption between 0.1 and 0.9 of the height")
        rows = []
        for t, p, q, f, *b in self.keys:
            d = np.asarray(q) - p
            if np.linalg.norm(d[[0, 2]]) < 1e-8 or not 0 < f < 180:
                raise ValueError("Aim away from the vertical camera axis and use 0 < FOV < 180")
            rows.append([t, *p, *unit(d), np.linalg.norm(d), f, b[0] if b else 0])
        self.spline = smooth(rows, self.sd)


def project(a):
    eye = a[:3]
    direction = unit(a[3:6])
    focus, fov, bank = a[6:9]
    right = unit(np.cross(direction, up))
    basis = np.column_stack((right, np.cross(right, direction), -direction)) @ roll(np.deg2rad(bank))
    view = np.eye(4)
    view[:3, :3] = basis.T
    view[:3, 3] = -basis.T @ eye
    lens = np.tan(np.deg2rad(fov / 2))
    near, far = 0.06, 900
    proj = np.array(
        [
            [16 / 9 / lens, 0, 0, 0],
            [0, 1 / lens, 0, 0],
            [0, 0, -(far + near) / (far - near), -2 * near * far / (far - near)],
            [0, 0, -1, 0],
        ]
    )
    return eye, basis, lens, proj @ view, focus


def _gate(keys, at, point, facing, near, lead, fov, bank, side):
    """Blend the shot's own camera path into a pose against the surface along one curve without corners."""
    point, facing = np.asarray(point, float), unit(np.asarray(facing, float))
    if near < 0.07 or lead <= 0.1:
        raise ValueError("Use near of at least 0.07 and lead above 0.1 s")
    rows = np.array([[t, *p, *q, f, b[0] if b else 0] for t, p, q, f, *b in keys], float)
    if not np.any(side * (at - rows[:, 0]) >= lead - 1e-6):
        raise ValueError(f"Keep at least one key {lead:g} s or more away from the cut")
    end = np.array([*(point + facing * near), *(point - facing * 0.5), fov, bank])
    curve = []
    for u in np.linspace(0, 1, 25):
        t = at - side * lead * (1 - u)
        own = np.array([np.interp(t, rows[:, 0], x) for x in rows[:, 1:].T])
        a = own + (end - own) * u**3 * (10 - 15 * u + 6 * u * u)
        curve.append((t, tuple(a[:3]), tuple(a[3:6]), a[6], a[7]))
    curve.append((at + side * 0.4, *curve[-1][1:]))
    return [k for k in keys if side * (at - k[0]) > lead + 0.02], curve


def dive(keys, at, point, facing, near=0.16, lead=0.8, fov=50, bank=0):
    """End a shot by flying into a surface until its colour fills the picture at the cut.

    point lies on the surface and facing points from it to the camera. lead is the length of the flight in seconds.
    Pair with emerge() on a surface of the same colour."""
    kept, curve = _gate(keys, at, point, facing, near, lead, fov, bank, 1)
    return kept + curve


def emerge(keys, at, point, facing, near=0.16, lead=0.8, fov=50, bank=0):
    """Start a shot against a surface and pull back out of it. The mirror image of dive()."""
    kept, curve = _gate(keys, at, point, facing, near, lead, fov, bank, -1)
    return curve[::-1] + kept


def metrics(shot, t):
    spline = shot.spline
    data = spline(t)
    vel, acc, jerk = (np.linalg.norm(spline(t, i)[:, :3], axis=1) for i in [1, 2, 3])
    rotation = Rotation.from_matrix(np.stack([project(a)[1] for a in data]))
    steps = np.rad2deg((rotation[1:] * rotation[:-1].inv()).magnitude()) if len(t) > 1 else np.zeros(1)

    def isolated(x):
        return max(0.0, np.max(x[1:-1] - np.maximum(x[2:], x[:-2]))) if len(x) > 2 else 0.0

    return dict(
        distance_H=np.linalg.norm(np.diff(data[:, :3], axis=0), axis=1).sum(),
        speed=max(vel),
        acceleration=max(acc),
        jerk=max(jerk),
        rotation_step_degrees=max(steps),
        isolated_rotation_deg=isolated(steps),
        isolated_jerk_pct=100 * isolated(jerk) / max(1e-8, max(jerk)),
    )
