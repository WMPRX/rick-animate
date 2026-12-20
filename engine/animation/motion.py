"""İnce Buz movement library. Times are seconds, angles radians, +Y is up.

All motion is evaluated at a given time, so cuts, fast scrubbing, and
out-of-order frames produce the same pose. All grip targets are world points.
"""
from math import cos, pi, sin

import numpy as np

from . import walk as _walk
from ..characters import _costume, _hair, _material, _skull, mitten, pose
from ..core import V, ease, lerp, roll, rot, sat, tilt, unit, up


def _scale(m, first, p, scale):
    if scale != 1:
        for v in m.v[first:]:
            v[:, :3] = p + scale * (v[:, :3] - p)


def _upright(draw, m, t, spec, p, yaw, scale, detail, **kwargs):
    if scale <= 0:
        raise ValueError("Scale must be positive")
    p = np.asarray(p, dtype=float)
    first, sole, contact = len(m.v), len(m.soles), len(m.contacts)
    h, H = draw(m, t, spec, p, yaw=yaw, **kwargs)
    if detail:
        detail(m, spec, h, H)
    if scale != 1:
        _scale(m, first, p, scale)
        h = p + (h - p) * scale
        for i in range(sole, len(m.soles)):
            m.soles[i] = tuple(p + (v - p) * scale for v in m.soles[i])
        for i in range(contact, len(m.contacts)):
            name, side, plant, heel, toe = m.contacts[i]
            m.contacts[i] = (name, side, plant, p+(heel-p)*scale, p+(toe-p)*scale)
    return h, H


def stand(m, t, spec, p, yaw=0, mood="neutral", hands=None, scale=1, *, detail=None, **kw):
    """Idle, nod, crouch, wave or hold. Hand targets follow pose's unscaled rig."""
    return _upright(pose, m, t, spec, p, yaw, scale, detail,
                    expression=mood, hands=hands, **kw)


def walk(m, t, spec, origin, yaw=0, *, stride=.85, cadence=2.3,
         scale=1, detail=None, running=False, **kw):
    """Use a fixed origin through an entire take, including camera cuts."""
    return _upright(_walk, m, t, spec, origin, yaw, scale, detail,
                    stride=stride, cadence=cadence, running=running, **kw)


def run(m, t, spec, origin, yaw=0, *, stride=.83, cadence=3.2, **kw):
    """The two runners' gait, with a brief airborne interval per step."""
    return walk(m, t, spec, origin, yaw, stride=stride, cadence=cadence, running=True, **kw)


def react(m, t, spec, p, yaw=0, *, phase=0, angry=False, both=False, scale=1, detail=None, **kw):
    """Onlooker reaction. Stagger the phases of different people in a crowd."""
    p = np.asarray(p)
    mood = "determined" if angry and sin(16*t+phase) > .17 else "surprised"
    y = .19*sin(t*8+phase)
    hands = [p+V(-.63, 1.53+.44*sin(phase+t*4), .34),
             p+V(.58+.187*sin(t*7), 2.69+y, .37)]
    if both:
        hands = [p+V(j*.46, 2.55+y, .51) for j in (-1, 1)]
    return stand(m, t, spec, p, yaw, mood, hands, scale, detail=detail,
                 turn=.109*sin(t*5+phase), nod=.10*sin(t*8+phase),
                 lean=.14+.05*sin(t*5), **kw)


def _body(m, t, spec, hip, A, h, H, mood, detail):
    who, slot = _material(m, spec, mood)
    m.shape(hip, [.005,.296,.367,.383,.341,.32,.243,.01],
            [0,.02,.087,.22,.87,1.,1.1,1.12], 5, slot, A, 33, .84)
    _skull(m, h, H, who, spec, slot)
    # The flat poses in the film use a closer-fitting cap and hair silhouette.
    if spec.style == "knit":
        m.shape(h,[.01,.50,.477,.39,.29,.145,.01],
                [.199,.2,.323,.445,.501,.534,.54],6,slot,H,37)
        m.shape(h,[.01,.51,.51,.499,.01],[.171,.171,.229,.311,.311],7,slot,H,37)
    elif spec.style == "swept":
        _hair(m, h, H, who, slot)
    else:
        _costume(m, t, hip, A, h, H, who, slot)
    if detail:
        detail(m, spec, h, H)


def prone(m, t, spec, p, yaw=0, sc=1, mood="determined", reach=0, wide=0,
          rotate=0, progress=1, look=0, grip=None, *, detail=None, tucked=False):
    """Lower from crouch to belly. Return [left,right] hands, head and head basis."""
    if sc <= 0:
        raise ValueError("Scale must be positive")
    progress, reach, wide = map(sat, (progress, reach, wide))
    first = len(m.v)
    p = np.asarray(p)
    L = rot(yaw)
    A = L @ tilt(1.53*progress) @ rot(rotate)
    hip = p + up*(1.11-.76*progress+.11*abs(sin(rotate)))
    h = hip + A@V(0,1.5,0) + up*(.19*progress)
    H = L @ tilt(.20+.065*cos(5*t)) @ roll(rotate) @ rot(look)
    _body(m, t, spec, hip, A, h, H, mood, detail)
    hands = []
    for i in (-1, 1):
        amp = i*sin(t*4.9)*(1-reach)*(1-wide)
        shoulder = hip + A@V(i*.327,.86,0)
        loc = V(i*(.61+.65*wide-.19*reach), 1.52+.36*amp+.71*reach-.64*wide, .235-.09*amp)
        if tucked or rotate != 0:
            loc = V(i*.41,.18,.11)
        hand = hip + A@loc
        if progress < 1:
            hand = lerp(p+L@V(i*.61,.64,.65), hand, progress)
        if grip is not None and i == 1:
            hand = p + (np.asarray(grip)-p)/sc
        elbow = (shoulder+hand)/2 + A@V(.198*i,-.144,.048)
        m.leg(shoulder, elbow, hand, i, .044)
        mitten(m, hand, elbow, i, A)
        hands.append(hand)
        thigh = hip + A@V(i*.167,.049,0)
        foot = hip + A@V(i*(.26+.053*amp),-1.25+.13*amp,.136)
        if progress < 1:
            foot = lerp(p+L@V(.19*i,.075,-.5), foot, progress)
        knee = (thigh+foot)/2 + A@V(i*(.107+.076*amp),.042,.065-.054*amp)
        m.leg(thigh, knee, foot, i, .041)
        m.ball(foot, (.104,.16,.143), 8, i, A)
    _scale(m, first, p, sc)
    m.soles.append((p, p+L@V(0,0,1.41*sc)))
    return [p+sc*(x-p) for x in hands] if sc != 1 else hands, p+(h-p)*sc, H


def crawl(m, t, spec, origin, yaw=0, *, speed=.336, lower=0, scale=1, **kw):
    """Local time from onset. Alternate limbs with a small forward weight transfer."""
    elapsed = max(0, t-lower)
    progress = ease(0, lower, t) if lower > 0 else 1
    travel = speed * (elapsed + .14*sin(elapsed*5))
    p = np.asarray(origin) + rot(yaw)[:, 2] * travel * scale
    return prone(m, t, spec, p, yaw, sc=scale, progress=progress, **kw)


def roll_sideways(m, t, spec, origin, yaw=0, *, duration=3.58, turns=2,
                  scale=1, distance=None, **kw):
    """Roll around the spine. Positive turns travel along local +X."""
    if duration <= 0:
        raise ValueError("Duration must be positive")
    u = ease(0, duration, t)
    if distance is None:
        distance = turns * 3.36 * scale
    p = np.asarray(origin) + rot(yaw)[:, 0]*(u*distance)
    return prone(m, t, spec, p, yaw, sc=scale, rotate=-2*pi*turns*u, tucked=True, **kw)


def swim(m, t, spec, x, z, fall, turn=0, sc=1, yaw=0, hold=None, *,
         detail=None, water_y=0, duration=.57):
    """Fall through the surface, bob and reach. fall is time since support failed."""
    if duration <= 0 or sc <= 0:
        raise ValueError("Duration and scale must be positive")
    u = ease(0, duration, fall)
    y = -(2.42*u+.58*sin(pi*u))*sc + .083*sin(7*t+x)*u
    p, A = V(x,water_y+y,z), rot(yaw)
    hands = [p+A@V(i*(.72+.125*sin(t*9)),2.41+.39*sin(7*t+i),.47) for i in (-1, 1)]
    if hold is not None:
        hands[1] = p + (np.asarray(hold)-p)/sc
    first = len(m.contacts)
    result = stand(m, t, spec, p, yaw, "surprised" if fall < 1.1 else "sad", hands,
                   sc, bank=.16*sin(t*6+x), turn=turn, nod=-.16, detail=detail)
    del m.contacts[first:]
    return result


def pull(m, t, spec, start, end, grip, u, sc=1, *, yaw=pi, detail=None):
    """Move out of the water onto forearms. Drive hand and rope from one world grip."""
    if sc <= 0:
        raise ValueError("Scale must be positive")
    u = sat(u)
    first = len(m.v)
    center = lerp(np.asarray(start), np.asarray(end), u)
    A = rot(yaw) @ tilt(1.51*u)
    h = center + up*(.42+.18*u+.35*sin(u*pi))
    H = rot(yaw-.58+.37*u) @ tilt(-.18+.27*u)
    hip = h - A@V(0,1.5,0) - up*.15*u
    _body(m, t, spec, hip, A, h, H, "sad" if u < .84 else "blink", detail)
    offset = rot(yaw-pi)
    hands = []
    for i in (-1, 1):
        sh = hip + A@V(i*.314,.87,0)
        hand = center+(np.asarray(grip)-center)/sc if i == 1 else center+offset@V(.55,.08,-.39)
        m.leg(sh, (sh+hand)*.5+offset@V(.14*i,.03,.16), hand, i, .04)
        mitten(m, hand, sh, i, A)
        hands.append(center+sc*(hand-center))
        foot = hip + A@V(i*.24,-1.19,.14)
        thigh = hip + A@V(i*.17,0,0)
        m.leg(thigh, (foot+thigh)/2+offset@V(i*.12,.01,.01), foot, i, .042)
        m.ball(foot, (.104,.16,.143), 8, i, A)
    _scale(m, first, center, sc)
    if u > .62:
        m.soles.append((center, center+offset@V(0,0,sc)))
    return hands, center+sc*(h-center), H


def rope(m, a, b, *, sag=.07, radius=.046, material=14, floor=0):
    """Join moving grips with a sagging cord, straightening under tension."""
    a, b = np.asarray(a), np.asarray(b)
    if np.linalg.norm(a-b) < 1e-6:
        return
    u = np.linspace(0, 1, 30)[:, None]
    path = a + (b-a)*u
    path[:, 1] -= sag*np.sin(pi*u[:, 0])
    path[1:-1, 1] = np.maximum(floor+radius, path[1:-1, 1])
    axis = unit(np.gradient(path,axis=0))
    # The rope stays in the vertical plane through both endpoints.
    normal = np.cross(up, b-a)
    x = unit(normal) if np.linalg.norm(normal)>1e-7 else V(1,0,0)
    z = np.cross(x,axis)
    theta = np.linspace(0, 2*pi, 10)[None,:,None]
    n = x*np.sin(theta)+z[:,None,:]*np.cos(theta)
    m.add(path[:,None,:]+radius*n, material, n=n)
