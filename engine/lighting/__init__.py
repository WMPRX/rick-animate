import numpy as np

from ..core import unit, up

SUNS = {
    "dawn": ((-0.942, 0.255, 0.206), 1.0, 0.0),
    "noon": ((-0.697, 0.68, 0.221), 0.0, 0.0),
    "dusk": ((0.856, 0.24, -0.35), 0.86, 0.24),
    "night": ((0.45, 0.62, -0.64), 0.0, 0.94),
    "alpine": ((-0.824, 0.557, -0.105), 0.0, 0.0),
    # Lower contrast keys for the toon style
    "morning": ((-0.60, 0.62, 0.50), 0.20, 0.0),
    "sunset": ((0.52, 0.33, -0.79), 0.92, 0.10),
    "moonlit": ((0.50, 0.66, 0.52), 0.0, 0.84),
    "parlor": ((-0.80, 0.52, 0.30), 0.42, 0.0),
}


def sunlight(o, scale, z, snap=0):
    x = unit(np.cross(up, z))
    y = np.cross(z, x)
    matrix = np.eye(4)
    matrix[:3, :3] = np.vstack([x, y, -z]) / scale
    matrix[:3, 3] = -matrix[:3, :3] @ o
    if snap:
        matrix[:2, 3] = np.round(matrix[:2, 3] * snap / 2) * 2 / snap
    return matrix
