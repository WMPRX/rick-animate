"""Fıçıdaki Ekmek: eleven seconds that use every device in docs/style.md. Silent narration track, captions carry the story."""
from math import pi, sin

import numpy as np

from engine.animation import glance
from engine.camera import Shot, dive, emerge
from engine.core import V, ease, lerp, rot, sat, tilt
from engine.scene import Scene
from engine.toon import (TONES, Atlas, B, act, barrel, card, counter, gaslamp, look, room, shader, shape, stride, tube, who, xray)
from engine.transitions import Transition

baker = who("Baker", "apron", "#c8323c", "#c8323c", "#6d3a22", "#fff0d8", "#f0c069", hat="mob", hair="short", beard="walrus", w=.46, L=1.22)
rival = who("Neighbour", "coat", "#c8323c", "#e6c469", "#3a2a30", "#2d2a50", "#35608f", hat="bowler", hair="short", beard="handle", w=.33, L=1.55)
guard = who("Guard", "coat", "#2c5d72", "#e6d2a0", "#8a4526", "#24343c", "#e9b13c", hat="flat", hair="short", beard="stub", w=.38, gear="glasses")

art = Atlas(2048)
art.plate("shop", "FIRIN", "#74242c", "#fadea0")
art.plate("days", "HIRSIZSIZ GÜN", "#1f5a4a", "#fff3d0")
art.digits()

SQUARE = V(0, -200, 0)                                  # second stage, far below the first
WX, WY, WW, WH = 0., 2.35, 2.9, 2.3                     # shop window


def loaf(m, p, s=1., R=np.eye(3)):
    m.ball(np.asarray(p, float), s * V(.30, .15, .17), 80, TONES["copper"], R, 19, 11)
    for x in (-.13, 0, .13):
        m.box(np.asarray(p, float) + s * (R @ V(x, .135, 0)), s * V(.035, .03, .17), 80, TONES["parchment"], R @ rot(.5))


def world(m):
    B(m, (0, -.2, 12), (40, .4, 24), 90)                 # cobbles
    for x, w in ((-4.7, 6.5), (4.7, 6.5)):              # facade around an open window
        B(m, (x, 3.6, .2), (w, 7.2, .4), 91, 3)
    B(m, (WX, .60, .2), (WW, 1.2, .4), 91, 3)
    B(m, (WX, 5.35, .2), (WW, 3.7, .4), 91, 3)
    for x in (-1, 1):
        B(m, (WX + x * (WW / 2 + .02), WY, .30), (.16, WH + .2, .5), 80, TONES["cream"])
    B(m, (WX, 1.12, .42), (WW + .5, .18, .62), 80, TONES["cream"])
    B(m, (WX, WY + WH / 2 + .02, .30), (WW + .3, .16, .5), 80, TONES["cream"])
    card(m, V(0, 4.75, .43), 4.2, 1.05, art.uv, "shop")
    for i in range(7):                                  # awning
        B(m, (-1.8 + .6 * i, 3.98, .85), (.6, .08, 1.0), 80, TONES["red" if i % 2 else "cream"], tilt(.42))
    B(m, (-10, 4, -1), (5, 8, 6), 91, 2)
    B(m, (10, 4.6, -1), (5, 9.2, 6), 91, 1)
    room(m, V(0, 0, -4.4), 9, 8.6, 6, (96, 1), (97, 0), front=False)
    B(m, (0, 1.05, -6.9), (5.4, .16, 1.1), 93, .5)      # bread table
    for x in (-2.4, 2.4):
        B(m, (x, .5, -6.9), (.2, 1., .9), 80, TONES["bark"])
    for x in (-2, -1.2, 1.2, 2.):
        loaf(m, V(x, 1.28, -6.8))
    gaslamp(m, V(4.1, 0, 2.2))
    o = SQUARE
    B(m, o + V(0, -.2, 0), (60, .4, 40), 90)
    for i, x in enumerate((-13, -6.5, 0, 6.5, 13)):
        B(m, o + V(x, 4 + .5 * (i % 2), -9), (6.4, 8 + i % 2, 4), 91, (1, 0, 4, 3, 2)[i])
        for a in (-1.6, 1.6):
            for y in (3.2, 5.8):
                B(m, o + V(x + a, y, -6.95), (1.1, 1.5, .12), 80, TONES["cream"])
                B(m, o + V(x + a, y, -6.90), (.85, 1.2, .12), 94, float((i + int(y)) % 2))
    gaslamp(m, o + V(-3.6, 0, -3))
    B(m, o + V(3.6, 1.9, -3.3), (.3, 3.8, .3), 80, TONES["bark"])
    B(m, o + V(5.6, 1.9, -3.3), (.3, 3.8, .3), 80, TONES["bark"])
    card(m, o + V(4.6, 4.36, -3.0), 2.7, .675, art.uv, "days")
    B(m, o + V(4.6, 4.36, -3.12), (2.86, .84, .2), 80, TONES["brass"])


def street(m, t):
    look(m, mist=(1., .72, .50, .22), grade=(1.06, .98, .90, .3), lamp=(0, 4.2, -4.6, 1.1))
    f = ease(1.15, 1.45, t)
    mood = "panic" if t > 1.2 else "neutral"
    act(m, t, baker, V(0, 0, -4.9), 0, mood, [(-lerp(.5, .72, f), lerp(1.3, 2.75, f), .35), (lerp(.5, .72, f), lerp(1.3, 2.7, f), .35)],
        nod=-.06 * f, bob=.05 * abs(sin(t * 9)) * f)


def face(m, t):
    look(m, grade=(1.04, .97, .92, .3), lamp=(.6, 4.0, -3.4, 1.0))
    act(m, t, baker, V(0, 0, -4.9), 0, "panic", [(-.74, 2.75, .35), (.74, 2.7, .35)], bob=.03 * sin(t * 14), turn=glance(t, .2, .45))


def night(m, t):
    look(m, mist=(.24, .30, .62, .30), grade=(.88, .94, 1.12, .4), lamp=(*(SQUARE + V(-3.6, 4.7, -3)), 1.5))
    act(m, t, rival, SQUARE, .10, "smug", [(-.22, 1.42, .42), (.62, 1.50, .55)], turn=glance(t, .16, 1.1, 2), gaze=(1, 0))
    loaf(m, SQUARE + V(.70, 1.70, .62), 1., rot(.4))
    barrel(m, SQUARE + V(1.75, 0, .35))


def reveal(m, t):
    look(m, mist=(.24, .30, .62, .30), grade=(.88, .94, 1.12, .4), lamp=(*(SQUARE + V(-3.6, 4.7, -3)), 1.5))
    p = SQUARE + V(1.75, 0, .35)
    k = ease(5.95, 6.15, t)
    for j in range(9):                                  # hidden loaves, drawn like anything else
        a = j * 2.4
        loaf(m, p + V(.20 * np.cos(a), .22 + .11 * j, .20 * np.sin(a)), .74, rot(a))
    if k < 1:
        barrel(m, p)
    else:
        with xray(m):
            barrel(m, p)
    act(m, t, rival, SQUARE + V(.25, 0, -.35), .35, "smug" if t < 6.3 else "shock", [None, (.60, 1.65, .55)], turn=.35, gaze=(1, -.6))


def morning(m, t):
    look(m, mist=(.80, .90, 1., .16), grade=(1.03, 1., .95, .25))
    n = 3 * sat((t - 8.5) / 1.25)
    whole, part = divmod(n, 1)
    counter(m, SQUARE + V(4.6, 3.35, -3.0), art, min(3., whole + ease(.55, 1., part)), places=2, s=1.25)
    act(m, t, guard, SQUARE + V(2.85, 0, -1.7), .25, "smile" if t > 9.6 else "neutral", [None, (.62, 1.3 + 1.15 * ease(9.5, 9.8, t), .5)], turn=.35 * (1 - ease(9.4, 9.8, t)))
    stride(m, t, baker, SQUARE + V(-18.0, 0, -1.0), pi / 2, step=.8, cadence=2.2, mood="smile")


def animate(m, t):
    dict(sokak=street, yuz=face, gece=night, fici=reveal, sayac=morning)[m.shot](m, t)


chest = V(.05, 1.72, -4.40)                               # both chests are the same red, so the cut disappears
shots = [
    Shot("sokak", 0, [(0, (3.4, 2.3, 8.2), (.2, 2.9, 0), 50, 3), (.45, (2.2, 2.4, 6.6), (.1, 2.7, -.5), 50, 2),
                      (1.1, (.2, 2.45, .9), (0, 2.5, -4.6), 56), (1.5, (0, 2.5, -1.3), (0, 2.55, -4.8), 54), (2.5, (0, 2.5, -1.6), (0, 2.55, -4.8), 52)],
         light="sunset", shadow=((0, 0, 0), 13), sd=.13),
    Shot("yuz", 2.3, dive([(2.2, (.6, 2.7, -.9), (0, 2.72, -4.8), 48, -3), (3.6, (.3, 2.7, -1.3), (0, 2.72, -4.8), 48, -2)],
                          3.6, chest, (0, 0, 1)), light="sunset", shadow=((0, 0, -4), 9), sd=.06, caption=.80),
    Shot("gece", 3.6, emerge([(3.6, (.6, 2.4, 6.4), (.7, 1.95, 0), 50, 1), (5.7, (.9, 2.3, 5.9), (.85, 1.9, 0), 50, 2)],
                             3.6, V(.19, 1.74, .27), (.10, 0, 1)), light="moonlit", shadow=(SQUARE, 11), sd=.06),
    Shot("fici", 5.7, [(5.6, (1.3, 2.2, 6.1), (1.0, 1.75, .1), 50, -4), (7.7, (1.25, 2.0, 5.4), (1.05, 1.6, .1), 48, -2)],
         light="moonlit", shadow=(SQUARE, 9)),
    Shot("sayac", 7.6, [(7.4, (4.5, 3.3, 3.0), (4.6, 3.45, -3), 48, 2), (9.0, (4.5, 3.2, 3.3), (4.6, 3.4, -3), 48, 1),
                        (9.9, (3.2, 2.7, 7.2), (3.9, 2.6, -2.4), 50), (11, (3.0, 2.7, 7.6), (3.8, 2.6, -2.4), 50)],
         light="morning", shadow=(SQUARE + V(2, 0, 0), 13), caption=.72),
]
for s in shots[2:]:                                     # the last three shots are written relative to the square
    s.keys = [(k[0], tuple(SQUARE + k[1]), tuple(SQUARE + k[2]), *k[3:]) for k in s.keys]
    s.__post_init__()

scene = Scene(length=11, shots=shots, world=world, animate=animate, cast=(baker.spec, rival.spec, guard.spec), music=0,
              shader=shader(), art=art.image, caption_words=2, caption_size=.8,
              transitions=(Transition("burst", 5.63), Transition("stencil", 6.13, ink="#12324a"), Transition("dissolve", 7.6, 9)))
