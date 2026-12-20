"""Prop and reaction blocking. Local seconds, world-space return values, +Y up."""
from math import pi, sin
import numpy as np

from .motion import stand
from ..core import V, align, ease, rot, tilt, unit


def shovel(m, t, spec, p, yaw=0, *, period=1.65, scale=1, detail=None):
    """Plant, push, lift and cast. Return hands, blade socket and shaft basis."""
    if period <= 0:
        raise ValueError("period must be positive")
    p, A = np.asarray(p), rot(yaw)
    u = (t / period) % 1
    drive = ease(.02, .42, u) - ease(.56, .98, u)
    lift = ease(.42, .70, u) - ease(.74, 1., u)
    toss = ease(.51, .74, u) - ease(.74, .99, u)
    # The socket, fingers and blade share a single rigid shaft.
    tip = A @ V(.30 + .59*toss, .28 + .85*lift, .85 + .67*drive)
    axis = A @ unit(V(-.34-.36*toss, 1.55-.53*lift, -.35-.57*drive))
    basis = A @ align(A.T @ axis)
    grips = [tip + d*axis for d in (1.83, 1.18)]
    stand(m, t, spec, p, yaw, "determined" if lift < .5 else "squint",
          [p+g for g in grips], scale, detail=detail, bob=-.25*drive+.06*lift,
          lean=.19+.30*drive-.17*lift, bank=-.10*toss, nod=.51-.31*lift, turn=.37*toss)
    socket = p+scale*tip
    m.rod(socket, socket+1.96*scale*axis, .042*scale, 44)
    m.rod(socket+1.70*scale*axis, socket+1.97*scale*axis, .056*scale, 35)
    m.box(socket-.045*scale*axis, scale*V(.64,.44,.07), 32, R=basis)
    m.box(socket-.243*scale*axis, scale*V(.65,.055,.081), 35, R=basis)
    return [p+scale*g for g in grips], socket, basis


def present(m, t, spec, p, yaw=0, *, span=.86, duration=.75, scale=1, detail=None):
    """Raise a clue, overshoot slightly and hold. Attach prop to center and basis."""
    if span <= 0 or duration <= 0:
        raise ValueError("span and duration must be positive")
    p, A = np.asarray(p), rot(yaw)
    u = t/duration
    lift = ease(0, .78, u)
    extra = lift-ease(.78, 1, u)
    center = A @ V(0, 1.29+.75*lift+.074*extra, .48+.26*lift)
    B = A @ tilt(-.51*(1-lift)-.06*extra)
    grips = [center + d*.5*span*B[:,0] for d in (-1,1)]
    stand(m, t, spec, p, yaw, "smile" if u >= .74 else "neutral",
          [p+g for g in grips], scale, detail=detail, nod=.43*(1-lift),
          lean=.08-.12*lift, bob=.04*extra)
    return [p+scale*g for g in grips], p+scale*center, B


def reveal(m, t, spec, p, yaw=0, *, delay=0, side=1, scale=1, detail=None):
    """Cue a glance, blink, recoil and asymmetric hand lift. Offset each witness."""
    p, A = np.asarray(p), rot(yaw)
    u = t-delay
    look = ease(0,.16,u)
    startle = ease(.15,.37,u)
    settle = ease(.39,.91,u)
    mood = "neutral" if u < .1 else "blink" if u < .17 else "surprised"
    grips = []
    for d in (-1,1):
        up = ease(.16,.49,u-(.062 if d*side < 0 else 0))
        grips.append(A @ V(d*(.48+.25*up-.08*settle), 1.4+1.31*up-.29*settle,
                            .1+.32*up))
    stand(m, t, spec, p, yaw, mood, [p+g for g in grips], scale, detail=detail,
          turn=side*.34*look*(1-.62*settle), nod=.17*look-.23*startle+.14*settle,
          lean=.10*look-.29*startle+.15*settle, bob=.11*(startle-settle))
    return [p+scale*g for g in grips]
