"""Score, effects and mix for HAYALET ORDU. Everything is synthesised here; only the voice is a recording.

python audio.py OUT.wav   -> 48 kHz stereo, about -14 LUFS, true peak below -1.5 dBTP
"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt, sosfiltfilt

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parents[1])]
from engine.audio import ffmpeg

SR = 48000
LENGTH = 94.9
N = round(LENGTH * SR)
rng = np.random.default_rng(1944)
BEAT = 1 / 2.2          # the crew's step, so the march and the boots share one clock

music = np.zeros((N + 6 * SR, 2))
fx = np.zeros((N + 6 * SR, 2))
hall = np.zeros((N + 6 * SR, 2))     # reverb send


# ------------------------------------------------------------------ tools
def clock(sec):
    return np.arange(int(sec * SR)) / SR


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def noise(sec):
    return rng.standard_normal(int(sec * SR))


def env(t, a, d):
    return np.minimum(1, t / a) * np.exp(-np.maximum(0, t - a) / d)


def fade(x, a=.005, b=.02):
    n, k = int(a * SR), int(b * SR)
    x = x.copy()
    x[:n] *= np.linspace(0, 1, n)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def sweep(f):
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def put(bus, at, s, v=1.0, pan=0.0, send=0.0):
    i = int(at * SR)
    if i < 0:
        s, i = s[-i:], 0
    n = min(len(s), len(bus) - i)
    if n <= 0:
        return
    g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414 * v
    bus[i:i + n] += s[:n, None] * g
    if send:
        hall[i:i + n] += s[:n, None] * g * send


def hz(n):
    """'C#4' or a MIDI number to Hz."""
    if isinstance(n, str):
        m = re.fullmatch(r"([A-G])([#b]?)(-?\d)", n)
        n = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)[m[1]] + dict(zip(("", "#", "b"), (0, 1, -1)))[m[2]] + 12 * (int(m[3]) + 1)
    return 440 * 2 ** ((n - 69) / 12)


# ------------------------------------------------------------------ instruments
def pizz(f, d=.38):
    t = clock(d * 2.4)
    s = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3.2 + 2.6 * k) / d * .42) / k ** 1.15 for k in range(1, 8))
    return fade(s * np.minimum(1, t / .003) + .25 * bp(noise(d * 2.4), 700, 2600) * np.exp(-t / .008), .001, .03) * .5


def tuba(f, d):
    t = clock(d + .10)
    s = sum(np.sin(2 * np.pi * f * k * t + .2 * k) / k ** 1.35 for k in range(1, 9))
    g = np.minimum(1, t / .028) * np.where(t < d, .72 + .28 * np.exp(-t / .12), .72 * np.exp(-(t - d) / .03))
    return fade(lp(s, 900) * g, .002, .02) * .42


def reed(f, d, vib=.004):
    t = clock(d + .07)
    w = np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 5.4 * t) * np.minimum(1, t / .25))) / SR
    s = sum(a * np.sin(2 * np.pi * k * w) for k, a in ((1, 1), (2, .10), (3, .42), (4, .06), (5, .20), (7, .09)))
    g = np.minimum(1, t / .022) * np.where(t < d, 1, np.exp(-(t - d) / .018))
    return fade((s + .02 * bp(noise(d + .07), 1500, 5000)) * g, .002, .015) * .36


def whistle(f, d):
    t = clock(d + .09)
    w = np.cumsum(f * (1 + .0075 * np.sin(2 * np.pi * 5.8 * t) * np.minimum(1, t / .18) - .03 * np.exp(-t / .022))) / SR
    n = bp(noise(d + .09), f * .93, min(20000, f * 1.07))
    g = np.minimum(1, t / .030) * np.where(t < d, 1, np.exp(-(t - d) / .025))
    return fade((np.sin(2 * np.pi * w) + .06 * np.sin(4 * np.pi * w) + .20 * n) * g, .003, .02) * .40


def bell(f, d=1.2):
    t = clock(d)
    return fade(sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * r / d) for k, a, r in ((1, 1, 4), (2.76, .35, 7), (5.4, .16, 13))) * np.minimum(1, t / .002), .001, .05) * .4


def piano(f, d=2.2):
    t = clock(d)
    s = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + 4e-4 * k * k) * t) * np.exp(-t * (1.1 + .75 * k)) / k ** 1.3 for k in range(1, 10))
    return fade(s * np.minimum(1, t / .004), .001, .2) * .5


def strings(fs, d, attack=.5):
    t = clock(d + .5)
    s = np.zeros(len(t))
    for f in fs:
        for c in (-.004, -.0015, .002, .0045):
            ph = (f * (1 + c) * t + rng.random()) % 1
            s += 2 * ph - 1
    g = np.minimum(1, t / attack) * np.where(t < d, 1, np.exp(-(t - d) / .16))
    return fade(lp(s, 1700) * g, .01, .05) / (4 * len(fs)) * 1.1


def kick():
    t = clock(.30)
    return fade(sweep(52 + 70 * np.exp(-t / .022)) * np.exp(-t / .085), .001, .03)


def snare(v=1.0):
    t = clock(.17)
    return fade(.62 * hp(noise(.17), 1500) * np.exp(-t / .045) * .5 + .45 * np.sin(2 * np.pi * 196 * t) * np.exp(-t / .032), .001, .02) * v


def tick():
    t = clock(.05)
    return fade(hp(noise(.05), 6500) * np.exp(-t / .012), .001, .01) * .5


# ------------------------------------------------------------------ score
# melodies as (beats, note); None = rest
MARCH = [(.5, "E4"), (.5, "G4"), (1, "C5"), (.5, "B4"), (.5, "C5"), (1, "G4"),
         (.5, "E4"), (.5, "G4"), (1, "A4"), (1.5, "G4"), (.5, None),
         (.5, "F4"), (.5, "A4"), (1, "D5"), (.5, "C5"), (.5, "A4"), (1, "F4"),
         (.5, "G4"), (.5, "F4"), (.5, "E4"), (.5, "D4"), (1.5, "G4"), (.5, None),
         (.5, "E4"), (.5, "G4"), (1, "C5"), (.5, "B4"), (.5, "C5"), (1, "G4"),
         (.5, "A4"), (.5, "C#5"), (1, "E5"), (.5, "D5"), (.5, "C#5"), (1, "A4"),
         (.5, "D5"), (.5, "F5"), (1, "D5"), (.5, "B4"), (.5, "G4"), (1, "B4"),
         (1, "C5"), (.5, "G4"), (.5, "G4"), (1.5, "C5"), (.5, None)]
MARCH_CHORDS = "C C Dm G C A G C".split()
SNEAK = [(.5, "A4"), (.5, None), (.5, "C5"), (.5, None), (.5, "B4"), (.5, "A4"), (.5, "G#4"), (.5, None),
         (.5, "A4"), (.5, None), (.5, "E4"), (.5, None), (.5, "F4"), (.5, "E4"), (.5, "D#4"), (.5, "E4"),
         (.5, "D4"), (.5, None), (.5, "F4"), (.5, None), (.5, "A4"), (.5, "G#4"), (.5, "A4"), (.5, None),
         (.5, "B4"), (.5, "A4"), (.5, "G#4"), (.5, "F4"), (1, "E4"), (1, None)]
SNEAK_CHORDS = "Am Am Dm E".split()
POMP = [(1.5, "A3"), (.5, "B3"), (1, "C4"), (1, "A3"), (1.5, "E4"), (.5, "D4"), (1, "C4"), (1, "B3"),
        (1.5, "A3"), (.5, "C4"), (1, "F4"), (1, "E4"), (1, "D#4"), (1, "B3"), (2, "E4")]
POMP_CHORDS = "Am Am F E".split()
ROOT = dict(C="C2", G="G2", F="F2", A="A2", Am="A2", Dm="D2", E="E2", Em="E2")
TRIAD = dict(C=("G3", "C4", "E4"), G=("G3", "B3", "D4"), F=("A3", "C4", "F4"), A=("A3", "C#4", "E4"),
             Am=("A3", "C4", "E4"), Dm=("A3", "D4", "F4"), E=("G#3", "B3", "E4"), Em=("G3", "B3", "E4"))
FIFTH = dict(C="G2", G="D2", F="C2", A="E2", Am="E2", Dm="A2", E="B2", Em="B2")


def play(t0, t1, tune, chords, lead, v, bass=pizz, chop=True, drums=0.0, start_bar=0, octave=0, harmony=False, last=True):
    """One section. Bars restart at t0 so every section enters on its own cut."""
    def at(b):
        return t0 + b * BEAT
    beats = (t1 - t0) / BEAT
    b = -4.0 * start_bar
    for dur, note in tune * 6:
        if b > beats - .3:
            break
        if note and b >= 0:
            f = hz(note) * 2 ** octave
            put(music, at(b), lead(f, dur * BEAT * .84), v, .12, .30)
            if harmony:
                put(music, at(b), reed(f * 2 ** (-4 / 12 if note[0] in "EAB" else -3 / 12), dur * BEAT * .8), v * .36, -.35, .25)
        b += dur
    for i in range(int(np.ceil(beats - .05))):
        c = chords[(i // 4 + start_bar) % len(chords)]
        if i % 2 == 0:
            f = hz(ROOT[c] if i % 4 == 0 else FIFTH[c])
            put(music, at(i), bass(f, .30), .62, -.08, .08)
            put(music, at(i), bass(f * 2, .24), .22, -.08, .08)
        elif chop:
            for k, nn in enumerate(TRIAD[c]):
                put(music, at(i), pizz(hz(nn), .15), .20, -.4 + .4 * k, .18)
        if drums:
            if i % 2 == 0:
                put(music, at(i), kick(), .55 * drums)
            else:
                put(music, at(i), snare(), .50 * drums, .15, .12)
            for q, g in ((.5, .20), (.75, .13)) if i % 4 != 3 else ((.25, .16), (.5, .24), (.75, .20)):
                put(music, at(i + q), snare(), g * drums, .15, .08)
            put(music, at(i + .5), tick(), .30 * drums, .4)


def roll(a, b, v0=.05, v1=.55):
    for t in np.arange(a, b, 1 / 22):
        u = (t - a) / (b - a)
        put(music, t, snare(), v0 + (v1 - v0) * u ** 1.6, .1, .15)


def hit(t, notes, v=1.0, low="C2"):
    put(music, t, tuba(hz(low), .30), .9 * v, 0, .3)
    put(music, t, kick(), .8 * v, 0, .2)
    put(music, t, snare(), .5 * v, .1, .3)
    for i, q in enumerate(notes):
        put(music, t, reed(hz(q), .20), .40 * v, -.4 + .4 * i, .4)


def score():
    play(0, 6.95, MARCH, MARCH_CHORDS, whistle, .52, tuba, drums=.8, octave=1)
    play(7.02, 12.6, SNEAK, SNEAK_CHORDS, reed, .44)
    roll(12.72, 14.18)
    hit(14.24, ("C4", "Eb4", "G4"), 1.0, "C2")
    # forty tons: a heavy crawl
    for i, (t, n) in enumerate(((15.40, "C2"), (15.86, "F#2"), (16.36, "C2"), (16.82, "Eb2"), (17.27, "D2"), (17.72, "C#2"), (18.18, "C2"))):
        put(music, t, tuba(hz(n), .30), .62, 0, .2)
        put(music, t, kick(), .35)
    play(19.02, 22.55, SNEAK, SNEAK_CHORDS, whistle, .30, octave=1)
    # the leak: the band slides out of tune with the tank
    t = clock(1.45)
    put(music, 23.2, fade(sum(sweep(hz(n) * (1 - .42 * (t / 1.45) ** 1.3)) for n in ("C4", "E4", "G4")) * np.exp(-t / 1.1), .02, .2) * .16, 1, 0, .3)
    roll(26.7, 27.62, .04, .40)
    play(24.96, 26.75, POMP, ["C", "C"], tuba, .30, tuba, chop=False, drums=.6)
    hit(27.66, ("G4", "C5", "E5"), .8)
    play(28.22, 32.40, MARCH, MARCH_CHORDS, reed, .52, tuba, drums=.9, harmony=True)
    # the ghost emblem: theremin over strings
    t = clock(2.35)
    f = np.interp(t, (0, .55, .75, 1.2, 1.4, 2.35), [hz(n) for n in ("E4", "A4", "C5", "C5", "B4", "A4")])
    put(music, 32.5, fade(sweep(f * (1 + .012 * np.sin(2 * np.pi * 6 * t))) * np.minimum(1, t / .15), .05, .35) * .24, 1, .1, .7)
    put(music, 32.46, strings([hz(n) for n in ("A2", "E3", "A3", "C4")], 2.2, .25), .50, 0, .4)
    play(34.86, 37.1, MARCH, MARCH_CHORDS, whistle, .46, tuba, drums=1.0, start_bar=4, octave=1, harmony=True)
    play(37.18, 40.38, SNEAK, SNEAK_CHORDS, reed, .40, chop=False)
    play(40.44, 47.25, MARCH, MARCH_CHORDS, whistle, .46, tuba, drums=.7, octave=1)
    play(47.32, 50.90, MARCH, MARCH_CHORDS, reed, .50, tuba, drums=.9, start_bar=4, harmony=True)
    # the night show
    put(music, 50.96, strings([hz(n) for n in ("A2", "E3", "B3")], 2.3, .8), .42, 0, .4)
    hit(53.52, ("A4", "C5", "E5"), .55, "A2")
    put(music, 53.6, strings([hz(n) for n in ("A2", "C3", "E3", "A3")], 2.6, .4), .34, 0, .4)
    for t in np.arange(56.42, 58.9, BEAT / 2):
        put(music, t, pizz(hz("A2" if int(t / BEAT) % 2 else "Bb2"), .16), .38, -.1, .1)
    play(59.0, 62.5, SNEAK, SNEAK_CHORDS, reed, .36)
    play(62.6, 64.6, SNEAK, SNEAK_CHORDS, reed, .32, start_bar=2)
    hit(65.08, ("A4", "D#5", "F#5"), .55, "A2")
    # headquarters
    play(66.36, 71.55, POMP, POMP_CHORDS, tuba, .50, tuba, drums=.55, octave=0)
    hit(71.70, ("G#4", "B4", "D5"), .6, "E2")
    play(72.24, 75.45, POMP, POMP_CHORDS, reed, .46, tuba, drums=.8, octave=1)
    # one goose guards the bridge
    for t, n in ((75.62, "E3"), (76.52, "C3"), (77.4, "E3")):
        put(music, t, pizz(hz(n), .5), .55, 0, .5)
    put(music, 77.95, bell(hz("E5")), .20, .2, .5)
    play(78.44, 84.15, MARCH, MARCH_CHORDS, whistle, .50, tuba, drums=1.0, octave=1, harmony=True)
    # home
    for t, d, ch in ((84.24, .95, ("F2", "C3", "A3", "C4", "F4")), (85.14, .95, ("G2", "D3", "B3", "D4", "G4")),
                     (86.06, .95, ("C3", "G3", "C4", "E4", "G4")), (87.0, 1.2, ("A2", "E3", "C4", "E4", "A4"))):
        put(music, t, strings([hz(n) for n in ch], d, .22), .80, 0, .5)
    for t, n in ((84.24, "A4"), (84.69, "C5"), (85.14, "B4"), (85.6, "D5"), (86.06, "E5"), (86.51, "G5"), (86.96, "E5"), (87.42, "C5")):
        put(music, t, piano(hz(n)), .50, .15, .5)
        put(music, t, bell(hz(n) * 2, .9), .07, .3, .5)
    # the thought
    put(music, 88.08, strings([hz(n) for n in ("A2", "E3", "G3", "C4")], 2.5, .7), .40, 0, .5)
    put(music, 90.74, strings([hz(n) for n in ("F2", "C3", "G3", "B3")], 2.4, .7), .44, 0, .5)
    for t, n in ((88.16, "E4"), (88.72, "G4"), (89.60, "A4"), (90.16, "E4"), (90.74, "C5"), (91.20, "B4"), (91.68, "G4"), (92.48, "A4"), (92.88, "B4")):
        put(music, t, piano(hz(n)), .42, .1, .6)
    # the last picture walks into the first one, so its beat belongs to the next lap
    t0 = LENGTH - 3 * BEAT
    hit(93.40, ("C5", "E5", "G5"), .55)
    for i in range(3):
        put(music, t0 + i * BEAT, tuba(hz(("C2", "G2", "C2")[i]), .22), .50)
        put(music, t0 + i * BEAT, kick(), .40)
        for q in (0, .5) if i < 2 else (0, .25, .5, .75):
            put(music, t0 + (i + q) * BEAT, snare(), .26, .15, .1)


# ------------------------------------------------------------------ effects
def step_grass(v=1.0):
    t = clock(.13)
    return fade((bp(noise(.13), 500, 3200) * env(t, .012, .030) * .55 + np.sin(2 * np.pi * 78 * t) * np.exp(-t / .03) * .5) * v)


def step_wood():
    t = clock(.10)
    return fade(bp(noise(.10), 250, 1500) * np.exp(-t / .014) + .5 * np.sin(2 * np.pi * 130 * t) * np.exp(-t / .025))


def thud(f=46, d=.5):
    t = clock(d)
    return fade(sweep(f + 60 * np.exp(-t / .03)) * np.exp(-t / (d * .32)) + .35 * lp(noise(d), 420) * np.exp(-t / (d * .16)), .001, .05)


def crash():
    t = clock(1.6)
    metal = sum(np.sin(2 * np.pi * f * t + i) * np.exp(-t / r) for i, (f, r) in enumerate(((143, .5), (217, .42), (331, .35), (487, .30), (712, .22), (1130, .15), (1740, .10))))
    return fade(.22 * metal + .5 * bp(noise(1.6), 200, 4200) * np.exp(-t / .11), .001, .1)


def boing(f=190, d=.5, up=1.5):
    t = clock(d)
    g = f * (1 + (up - 1) * t / d) * (1 + .22 * np.sin(2 * np.pi * 15 * t) * np.exp(-t / .22))
    return fade((sweep(g) + .3 * sweep(2 * g)) * np.exp(-t / (d * .45)), .003, .04) * .6


def squeak(a=700, b=1200, d=.16):
    t = clock(d)
    f = np.linspace(a, b, len(t)) * (1 + .02 * np.sin(2 * np.pi * 60 * t))
    return fade((sweep(f) + .4 * sweep(2.01 * f)) * np.sin(np.pi * t / d) ** .6, .004, .02) * .34


def pop(f=420):
    t = clock(.09)
    return fade(sweep(f * (1 + 1.6 * t / .09)) * np.exp(-t / .025), .001, .01) * .8


def whoosh(d=.35, lo=350, hi=2600):
    n = int(d * SR)
    x = noise(d)
    out = np.zeros(n)
    seg = 24
    e = np.linspace(0, n, seg + 1).astype(int)
    for i in range(seg):
        f = lo * (hi / lo) ** np.sin(np.pi * (i + .5) / seg)
        w = np.zeros(n)
        a, b = max(0, e[i] - n // seg), min(n, e[i + 1] + n // seg)
        w[a:b] = np.hanning(b - a)
        out += bp(x, f * .7, min(20000, f * 1.45)) * w
    return fade(out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.3, .01, .02) * .55


def hiss(d):
    t = clock(d)
    return fade(bp(noise(d), 2200, 9000) * (np.exp(-t / (d * .6))) + .22 * sweep(900 - 520 * t / d + 60 * np.sin(2 * np.pi * 23 * t)) * np.exp(-t / d), .004, .15) * .42


def pump():
    t = clock(.26)
    return fade(bp(noise(.26), 500, 2400) * np.sin(np.pi * t / .26) ** 1.4, .01, .02) * .8


def honk(f=330, d=.20):
    t = clock(d)
    g = f * (1 + .10 * np.sin(np.pi * t / d))
    w = np.cumsum(g) / SR
    s = 2 * (w % 1) - 1
    return fade(bp(s, 500, 2600) * np.sin(np.pi * t / d) ** .5, .008, .03) * 1.0


def slap():
    t = clock(.16)
    return fade(bp(noise(.16), 300, 5200) * np.exp(-t / .016) + .6 * np.sin(2 * np.pi * 120 * t) * np.exp(-t / .03), .001, .02)


def shutter():
    t = clock(.22)
    s = hp(noise(.22), 1800) * (np.exp(-t / .006) + .8 * np.where(t > .075, np.exp(-(t - .075) / .010), 0))
    return fade(s, .001, .02)


def ding(f=1980, d=.8):
    return bell(f, d)


def engine_noise(d, f=31, rough=1.0):
    t = clock(d)
    f0 = f * (1 + .03 * np.sin(2 * np.pi * .7 * t) + .012 * np.sin(2 * np.pi * 3.1 * t))
    w = np.cumsum(f0) / SR
    s = sum(np.sin(2 * np.pi * k * w + k) / k ** .75 for k in range(1, 14))
    s *= .7 + .3 * np.sin(2 * np.pi * w / 2)
    return lp(s, 420) * .22 + lp(noise(d), 260) * .55 * rough


def tracks(d, rate=13):
    out = np.zeros(int(d * SR))
    t = clock(.09)
    for k in np.arange(0, d - .1, 1 / rate):
        s = sum(np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t / .016) for f in rng.uniform((420, 900, 1500), (640, 1300, 2300)))
        i = int((k + rng.uniform(-.006, .006)) * SR) if k else 0
        out[i:i + len(t)] += s[:len(out) - i] * rng.uniform(.5, 1)
    return out * .22


def swell(x, a, b):
    n = len(x)
    return x * np.minimum(1, np.minimum(np.arange(n) / (a * SR), (n - np.arange(n)) / (b * SR)))


def propeller_hum(d, f=74, bend=0.0):
    t = clock(d)
    w = np.cumsum(f * (1 - bend * t / d)) / SR
    return lp(sum(np.sin(2 * np.pi * k * w) / k for k in range(1, 12)), 1300) * .30 * (.75 + .25 * np.sin(2 * np.pi * w / 3))


def birds(a, b, v=.05):
    for t0 in np.arange(a + .2, b - .3, 1.15):
        t0 += rng.uniform(0, .5)
        f = rng.uniform(2900, 4300)
        for k in range(rng.integers(2, 5)):
            t = clock(.07)
            put(fx, t0 + k * .10, fade(sweep(f * (1 + .25 * np.sin(np.pi * t / .07 * rng.choice((1, 2))))) * np.sin(np.pi * t / .07), .004, .01), v, rng.uniform(-.8, .8), .4)


def crickets(a, b, v=.030):
    t = clock(b - a)
    s = np.sin(2 * np.pi * 4350 * t) * (np.sin(2 * np.pi * 27 * t) > .1) * (np.sin(2 * np.pi * 1.7 * t) > -.2)
    put(fx, a, swell(lp(s, 7000), .15, .15), v, .5)
    put(fx, a, swell(np.roll(lp(s, 7000), 9000), .15, .15), v * .7, -.6)


def static(d):
    return bp(noise(d), 700, 3600) * (.6 + .4 * np.interp(np.arange(int(d * SR)), np.linspace(0, d * SR, 40), rng.random(40)))


def morse(at, text, v=.10):
    u = .052
    for ch in text:
        if ch == " ":
            at += 3 * u
            continue
        d = u if ch == "." else 3 * u
        t = clock(d)
        put(fx, at, fade(np.sin(2 * np.pi * 820 * t), .004, .006), v, .25, .1)
        at += d + u


def effects():
    birds(0, 6.9); birds(7, 12.5, .06); birds(19, 24.6, .04); birds(40.4, 47.2, .04); birds(75.6, 78.3, .06); birds(84.2, 88, .04)
    # 1. boots on the shared beat, then the throw
    for k in range(13):
        put(fx, k * BEAT, step_grass(), .50, .2 * (-1) ** k)
    for t, a, b in ((.55, 520, 640), (1.45, 600, 500), (2.6, 560, 760), (3.5, 720, 560)):
        put(fx, t, squeak(a, b, .22), .30, -.2)
    put(fx, 5.62, whoosh(.55), .60, 0, .1)
    put(fx, 6.30, boing(150, .55, 1.35), .85, 0, .25)
    put(fx, 6.30, thud(70, .30), .45)
    put(fx, 6.62, boing(210, .30, 1.3), .38, 0, .2)
    # 2. villagers
    put(fx, 8.10, squeak(500, 900, .12), .22, -.3)
    for t in (9.10, 9.36, 9.62):
        put(fx, t, squeak(1300, 1500, .09), .20, -.35)
    put(fx, 10.35, honk(350, .16), .32, 0, .2)
    for i, t in enumerate(np.arange(11.98, 12.6, .13)):
        put(fx, t, pop(210 - 12 * i), .42, -.3)
    # 3. the real one
    t = clock(1.4)
    put(fx, 12.84, swell(sweep(1500 - 1050 * (t / 1.4) ** 1.4), .3, .02) * .13, 1, -.1, .2)
    put(fx, 14.24, thud(38, 1.1), 1.35, 0, .3)
    put(fx, 14.24, crash(), .95, 0, .35)
    for i in range(6):
        put(fx, 14.62 + .11 * i, step_grass(), .14, rng.uniform(-.7, .7))
    t = clock(.5)
    put(fx, 15.36, swell(tracks(.5, 26), .02, .02), .55, -.2)
    for i in range(4):
        put(fx, 15.86 + .045 * i, boing(420 + 130 * i, .5, 1.7), .42, -.5 + .3 * i, .2)
    put(fx, 15.86, ding(1480), .40, 0, .2)
    for t in np.arange(16.42, 17.95, 1 / 6.8):
        put(fx, t, bp(noise(.12), 300, 1500) * np.exp(-clock(.12) / .03), .34, -.5)
    put(fx, 16.5, squeak(240, 300, .5), .28, -.4)
    put(fx, 17.25, squeak(260, 330, .55), .28, -.2)
    put(fx, 18.05, hiss(.55)[: int(.5 * SR)] * .5, .5, -.4)
    # 4. rubber
    for t in (19.44, 19.71):
        put(fx, t, boing(260, .20, 1.15), .85, .1, .1)
        put(fx, t, slap(), .30, .1)
    put(fx, 20.05, squeak(300, 820, .42), .75, .1)
    put(fx, 21.12, boing(230, .34, 1.8), .62, .1, .1)
    for k in range(4):
        t = 21.34 + (k + .35) / 2.9
        put(fx, t, pump(), .75, .3)
        put(fx, t + .02, squeak(330 + 90 * k, 420 + 120 * k, .20), .34, -.2)
    put(fx, 22.72, honk(340, .14), .5, .3, .1)
    put(fx, 23.16, pop(700), 1.0, .1, .1)
    put(fx, 23.18, hiss(1.75), .95, 0, .1)
    put(fx, 24.05, honk(300, .20), .7, .2, .15)
    put(fx, 24.32, honk(270, .26), .7, .2, .15)
    # 5. the crew
    for t in (24.98, 25.10):
        put(fx, t, step_wood(), .55)
    for i in range(4):
        put(fx, 27.66 + .05 * i, pop(360 + 90 * i), .80, -.6 + .4 * i, .1)
    put(fx, 27.68, whoosh(.45), .42)
    for t in (28.30, 28.48, 28.66):
        put(fx, t, swell(bp(noise(.15), 900, 4200), .05, .06), .30, -.3)
    put(fx, 28.93, ding(2350, .5), .30, .1, .2)
    put(fx, 29.42, squeak(900, 1300, .16), .28, .4)
    put(fx, 29.55, whoosh(.42, 250, 1500), .62)
    put(fx, 29.95, thud(80, .30), .80, 0, .15)
    crackle = np.zeros(int(1.8 * SR))
    for i in rng.integers(0, len(crackle) - 200, 60):
        crackle[i:i + 60] += rng.uniform(-1, 1) * np.exp(-np.arange(60) / 14)
    put(fx, 30.62, crackle, .30)
    put(fx, 30.62, squeak(400, 1500, .18), .35, .1)
    for t in np.arange(32.52, 33.3, .10):
        put(fx, t, squeak(520, 580, .06), .28, -.3)
    put(fx, 33.35, thud(90, .25), .50)
    put(fx, 33.86, slap(), .24, 0, .1)
    put(fx, 34.88, thud(70, .3), .42)
    t = clock(1.9)
    crowd = bp(noise(1.9), 350, 1700) * (.6 + .4 * np.sin(2 * np.pi * 4.7 * t)) * .5
    put(fx, 35.2, swell(crowd, .5, .5), .36, 0, .5)
    # 6. tiptoe
    crickets(37.2, 40.4)
    for k in range(4):
        put(fx, 37.18 + (k + .5) / 2.1, step_grass(), .26, .1 * (-1) ** k)
    for t in (37.9, 38.9, 39.8):
        put(fx, t, lp(thud(36, 1.2), 160), .55, .6, .9)
    put(fx, 39.10, swell(hp(noise(.45), 3000), .04, .15), .16)
    # 7. the balloon fleet
    for k in range(9):
        put(fx, 40.6 + .235 * k, boing(170 + 26 * (k % 5), .22, 1.7), .40, rng.uniform(-.7, .7), .15)
        put(fx, 40.55 + .235 * k, pump(), .22, 0)
    put(fx, 42.72, swell(tracks(1.0, 9), .02, .1) * .5, .5)
    put(fx, 43.72, squeak(800, 300, .18), .45, .1)
    put(fx, 43.92, boing(300, .3, .6), .55, .1)
    put(fx, 44.32, crash()[: int(.5 * SR)] * .5, .30, .1)
    put(fx, 44.86, whoosh(.55, 250, 1700), .60)
    put(fx, 45.5, slap(), .28)
    # spotter plane passes
    hum = propeller_hum(3.9, 88, .16)
    put(fx, 47.1, swell(hum, .5, .9), .52, 0, .1)
    put(fx, 49.80, shutter(), .95, 0, .05)
    put(fx, 50.33, shutter(), .75, 0, .05)
    # 8. the night show
    crickets(50.96, 53.45)
    put(fx, 50.96, swell(engine_noise(2.55, 38, .5), .9, .12), .50, .2)
    put(fx, 52.95, squeak(1500, 1150, .20), .16, .2)
    put(fx, 53.50, slap(), .75, .4)
    put(fx, 53.52, squeak(900, 2300, .16), .30, .2, .3)
    d = 5.40
    roar = engine_noise(d, 29) * 1.0 + tracks(d, 12) * .75
    g = np.interp(clock(d), (0, .12, 1.8, 2.0, 2.85, 2.95, 5.2, d), (0, 1, 1, .72, .62, .55, .42, 0))
    put(fx, 53.55, roar * g, .95, 0, .35)
    for t in np.arange(56.75, 58.9, .29):
        put(fx, t, step_wood(), .12, .4)
        put(fx, t + .07, ding(2600, .12), .10, -.1)
    put(fx, 59.02, squeak(1700, 500, .16), .35, -.2)
    put(fx, 59.05, crackle, .24)
    put(fx, 59.62, swell(bp(noise(.30), 900, 2600) * (.5 + .5 * np.sin(2 * np.pi * 24 * clock(.30))), .06, .08), .26, .1)
    put(fx, 60.22, swell(static(2.3), .08, .1), .085)
    morse(60.40, ".... .- -.-- .- .-.. . -", .085)
    put(fx, 62.60, swell(static(2.0), .05, .1), .05)
    for t in np.arange(62.75, 64.5, .37):
        put(fx, t, swell(bp(noise(.20), 250, 900), .06, .1), .32, .5)
    crickets(64.66, 66.3)
    put(fx, 65.05, whoosh(.25), .40)
    put(fx, 65.33, slap(), .45)
    # 9. headquarters
    put(fx, 66.44, thud(90, .22), .32, 0, .2)
    for t in (67.62, 68.02, 68.45):
        put(fx, t, slap(), .85, 0, .12)
        put(fx, t, thud(85, .20), .42)
    put(fx, 68.62, whoosh(.22, 700, 2600), .24)
    rumble = swell(engine_noise(2.0, 29) + tracks(2.0, 12) * .5, .4, .25)
    put(fx, 69.75, lp(rumble, 520), .50, 0, .4)
    for t in np.arange(70.0, 71.5, .11):
        put(fx, t, ding(3100, .08), .035, .3)
    put(fx, 71.70, pop(880), .95, 0, .1)
    put(fx, 72.05, ding(2500, .5), .24, .3, .2)
    put(fx, 72.55, swell(bp(noise(1.2), 260, 1300), .15, .2), .50, 0)
    put(fx, 72.6, swell(tracks(1.1, 15), .1, .1), .30)
    put(fx, 73.75, slap(), .35)
    # 10. the empty bridge
    put(fx, 74.02, swell(engine_noise(1.75, 33) + tracks(1.75, 14) * .7, .10, .5), .62, -.2)
    for k in range(5):
        put(fx, 74.02 + k / 2.9, step_grass(), .45, .2)
    t = clock(2.8)
    put(fx, 75.56, swell(bp(noise(2.8), 260, 700) * (.6 + .4 * np.sin(2 * np.pi * .5 * t)), .5, .3), .26, 0, .2)
    for t in (75.95, 77.05):
        put(fx, t, squeak(620, 520, .35), .13, -.4, .3)
    put(fx, 77.45, honk(330, .22), .75, .15, .3)
    put(fx, 78.44, swell(engine_noise(1.65, 34) + tracks(1.65, 14) * .8, .06, .12), .66)
    for k in range(5):
        put(fx, 78.44 + k / 2.6, step_wood(), .30, .3)
    put(fx, 79.45, honk(360, .16), .4, .3, .2)
    # 11. the tally
    for k in range(23):
        put(fx, 80.12 + 2.05 * (k / 23) ** .92, swell(bp(noise(.065), 1700, 5200), .015, .03), .34, -.2)
    for k in range(18):
        put(fx, 82.66 + 1.35 * k / 18, pop(300 + 28 * k), .40, rng.uniform(-.5, .5), .08)
    # 12. home
    for k in range(5):
        put(fx, 84.24 + k / 2.3, step_grass(), .34, .2)
    put(fx, 86.20, whoosh(.5, 250, 1500), .28)
    for t, f in ((86.62, 1319), (86.95, 1568), (87.3, 2093)):
        put(fx, t, ding(f, .7), .16, .2, .4)
    # 13. the last heavy tank sinks, the shadow falls
    put(fx, 88.55, swell(lp(noise(2.0), 380), .4, .4), .50)
    for t in (88.7, 89.15, 89.7, 90.2):
        put(fx, t, pop(130), .55, rng.uniform(-.4, .4))
    put(fx, 90.12, honk(280, .24), .38, 0, .3)
    put(fx, 90.74, lp(thud(34, 1.6), 180), .80, 0, .6)
    put(fx, 92.45, whoosh(.35), .42)
    put(fx, 92.80, ding(2350, .6), .30, .1, .3)
    put(fx, 93.36, whoosh(.25), .30)
    for i in range(3):
        put(fx, LENGTH - (3 - i) * BEAT, step_grass(), .50, .2 * (-1) ** i)
    put(fx, 94.02, honk(340, .16), .42, 0, .15)


# ------------------------------------------------------------------ mix
def reverb(x):
    n = int(1.5 * SR)
    t = np.arange(n) / SR
    out = np.zeros((len(x) + n - 1, 2))
    for c in range(2):
        ir = lp(hp(np.random.default_rng(c + 5).standard_normal(n), 260), 5200) * np.exp(-t / .30) * np.minimum(1, t / .012)
        out[:, c] = fftconvolve(x[:, c], ir / np.sqrt((ir ** 2).sum()))
    return out[: len(x)]


def rms(x, sec):
    return np.sqrt(np.maximum(1e-12, uniform_filter1d(x * x, int(sec * SR), mode="constant")))


def loudness(x):
    p = subprocess.run([ffmpeg(), "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       input=x.astype("<f4").tobytes(), capture_output=True, check=True).stderr.decode()
    p = p[p.rindex("Summary"):]
    return float(re.search(r"I:\s+(-?[\d.]+)", p)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", p)[1])


def limit(x, ceil):
    """Look-ahead limiter on 4x peaks."""
    from scipy.signal import resample_poly
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[: 4 * len(x)].reshape(-1, 4).max(1)
    need = np.minimum(1, ceil / np.maximum(pk, 1e-9))
    w = int(.005 * SR)
    g = -maximum_filter1d(-need, 2 * w + 1)
    g = uniform_filter1d(g, w)
    slow = -maximum_filter1d(-g, int(.03 * SR))
    return x * uniform_filter1d(np.minimum(g, slow), w)[:, None]


def main(out):
    raw = subprocess.run([ffmpeg(), "-loglevel", "error", "-i", str(HERE / "voice.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, "<f4").astype(float)
    v = np.pad(v, (0, max(0, N - len(v))))[:N]
    v = sosfiltfilt(butter(2, 75, "high", fs=SR, output="sos"), v)
    v = v + .28 * hp(v, 3200, 1)                                    # presence
    level = rms(v, .12)
    ref = np.percentile(level, 85)
    v *= (np.maximum(level, ref * .22) / ref) ** -.38                # gentle levelling
    v *= .16 / np.sqrt((v[level > ref * .2] ** 2).mean())
    v[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR))

    score()
    effects()
    wet = reverb(hall)[:N]
    m, e = music[:N], fx[:N]
    thick = rms(m.mean(1), 1.2)                                     # even out thin and full sections
    m = m * ((thick + .02) / (np.median(thick) + .02))[:, None] ** -.45
    # effects share the ceiling: tame their peaks before they meet the voice
    e = np.tanh(e * 1.15) / 1.15
    talk = np.clip(rms(v, .10) / .10, 0, 1)
    talk = uniform_filter1d(maximum_filter1d(talk, int(.16 * SR)), int(.12 * SR))
    dm = 10 ** (-7.5 * talk / 20)[:, None]
    de = 10 ** (-3.5 * talk / 20)[:, None]
    body = v[:, None] * 1.0
    stems = dict(voice=body, music=m * dm * .40, fx=e * de * .44, hall=wet * dm * .16)
    x = sum(stems.values())
    x[: int(.004 * SR)] *= np.linspace(0, 1, int(.004 * SR))[:, None]
    x[-int(.010 * SR):] *= np.linspace(1, 0, int(.010 * SR))[:, None]
    g = 1.0
    for _ in range(4):
        y = limit(x * g, 10 ** (-1.9 / 20))
        i, p = loudness(y)
        if abs(i + 14) < .12:
            break
        g *= 10 ** ((-14 - i) / 20)
    live = level > ref * .3
    back = sum(s for k, s in stems.items() if k != "voice")
    print(f"loudness {i:.1f} LUFS, true peak {p:.1f} dBTP, voice over bed {20 * np.log10(np.sqrt((v[live] ** 2).mean()) / np.sqrt((back[live] ** 2).mean())):.1f} dB")
    a = (np.clip(y, -1, 1) * 32767).astype("<i2")
    subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", str(out)], input=a.tobytes(), check=True)
    if "--stems" in sys.argv:
        for k, s in stems.items():
            q = (np.clip(np.broadcast_to(s, (N, 2)) * g, -1, 1) * 32767).astype("<i2")
            subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", str(Path(out).with_name(k + ".wav"))], input=q.tobytes(), check=True)


if __name__ == "__main__":
    main(sys.argv[1])
