"""Original score, synthesized foley and the final mix. Nothing here moves the voice.
python stories/kolera/sound.py  ->  out/mix.wav (48 kHz, about -14 LUFS, true peak under -1 dBTP)"""
import re, subprocess
from pathlib import Path
import numpy as np
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt

P = Path(__file__).resolve().parent
SR, LEN = 48000, 94.6
N = round(SR * LEN)
rng = np.random.default_rng(1854)
pi = np.pi
music, fx = np.zeros((N, 2)), np.zeros((N, 2))
clock = lambda d: np.arange(int(SR * d)) / SR
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
osc = lambda t, f: np.sin(2 * pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)
gate = lambda t, a, d: (1 - np.exp(-t / a)) * np.exp(-t / d)


def band(t, lo, hi):
    s = sosfilt(butter(2, [lo, hi], fs=SR, btype="band", output="sos"), rng.normal(size=len(t) + 2400))[2400:]
    return s / (s.std() + 1e-9)


def low(x, f):
    return sosfilt(butter(2, f, fs=SR, output="sos"), x)


def put(bus, at, s, pan=0.):
    i = round(SR * at)
    if i < 0:
        s, i = s[-i:], 0
    j = min(N - i, len(s))
    if j > 0:
        bus[i:i + j] += s[:j, None] * np.sqrt([.5 - .47 * pan, .5 + .47 * pan]) * 1.41


# ------------------------------------------------------------------ instruments
def pizz(at, n, v, pan=0., d=.20):
    f = hz(n); t = clock(5 * d)
    s = sum(g * np.sin(2 * pi * f * h * t) * np.exp(-t * (1 + .7 * h) / d) for h, g in ((1, 1), (2, .55), (3, .32), (4, .16), (5, .10), (7, .05)))
    put(music, at, v * (s * (1 - np.exp(-t / .0015)) + .18 * band(t, 600, 2600) * np.exp(-t / .008)), pan)


def bass(at, n, v, d=.30):
    f = hz(n); t = clock(5 * d)
    s = osc(t, f * (1 + .02 * np.exp(-t * 50))) + .5 * osc(t, 2 * f) * np.exp(-t / .15) + .22 * osc(t, 3 * f) * np.exp(-t / .07)
    put(music, at, v * s * gate(t, .004, d))


def bell(at, n, v, pan=0., d=.9):
    f = hz(n); t = clock(4 * d)
    s = np.sin(2 * pi * f * t + 1.1 * np.exp(-t / .12) * np.sin(2 * pi * f * 3.51 * t)) * np.exp(-t / d) + .25 * np.sin(2 * pi * f * 4 * t) * np.exp(-t / .16)
    put(music, at, v * s * (1 - np.exp(-t / .001)), pan)


def reed(at, n, dur, v, pan=0., vib=.004):                  # clarinet colour: odd partials
    f = hz(n); t = clock(dur + .12); ph = 2 * pi * np.cumsum(f * (1 + vib * np.sin(2 * pi * 5.2 * t) * np.minimum(1, t / .25))) / SR
    s = np.sin(ph) + .42 * np.sin(3 * ph) + .20 * np.sin(5 * ph) + .07 * np.sin(7 * ph) + .06 * np.sin(2 * ph)
    env = np.minimum(1, t / .03) * np.clip((dur + .1 - t) / .10, 0, 1)
    put(music, at, v * s * env * (.85 + .15 * np.exp(-t / .1)), pan)


def tuba(at, n, dur, v):
    f = hz(n); t = clock(dur + .1); ph = 2 * pi * f * t
    s = np.sin(ph) + .6 * np.sin(2 * ph) + .33 * np.sin(3 * ph) + .15 * np.sin(4 * ph)
    put(music, at, v * low(s, 900) * np.minimum(1, t / .02) * np.clip((dur + .1 - t) / .1, 0, 1) * np.exp(-t / .5))


def strings(at, notes, dur, v, a=.35, rel=.6, trem=0., bright=1800, swell=0.):
    t = clock(dur + rel); env = np.minimum(1, t / a) * np.clip((dur + rel - t) / rel, 0, 1) * (1 + swell * t / dur)
    if trem:
        env = env * (.55 + .45 * np.abs(np.sin(pi * trem * t)))
    for i, n in enumerate(notes):
        s = 0
        for k in (-1, 0, 1):
            f = hz(n) * (1 + .0028 * k + .0022 * np.sin(2 * pi * (4.7 + .3 * k) * t + i + k))
            p = np.cumsum(f) / SR + rng.random()
            s = s + 2 * (p % 1) - 1
        put(music, at, v * low(s, bright) * env, (-.55, .5, -.2, .3, 0)[i % 5])


def timp(at, v, n=38):
    t = clock(1.6); f = hz(n)
    put(music, at, v * (osc(t, f * (1 + .25 * np.exp(-t * 40))) + .3 * osc(t, 1.5 * f) * np.exp(-t / .2) + .15 * band(t, 60, 400) * np.exp(-t / .05)) * gate(t, .002, .42))


def brush(at, v, hi=9000, pan=.25):
    t = clock(.14); put(music, at, v * band(t, 2600, hi) * gate(t, .004, .03), pan)


def riser(at, dur, v, lo=300, hi=6000):
    t = clock(dur); u = t / dur
    x = rng.normal(size=len(t)); o = np.zeros_like(x); m = 12
    for k in range(m):                                      # noise swept through slices of bands
        c = lo * (hi / lo) ** ((k + .5) / m); w = np.exp(-((u * m - k - .5) / 1.1) ** 2)
        o += band(t, c * .75, c * 1.3) * w
    put(music, at, v * o * u ** 1.6)


# ------------------------------------------------------------------ score
CH = {"Dm": (38, 62, 65, 69), "Gm": (43, 62, 67, 70), "A7": (45, 61, 64, 67), "Bb": (46, 62, 65, 70), "Eb": (39, 63, 67, 70), "F": (41, 60, 65, 69),
      "C": (36, 60, 64, 67), "D": (38, 62, 66, 69), "G": (43, 62, 67, 71), "A": (45, 61, 64, 69), "Em": (40, 59, 64, 67), "Bm": (47, 62, 66, 71)}


def section(a, b, chords, beats, groove, v=1., tune=None, voice="pizz", tv=1.):
    bar = (b - a) / len(chords); bt = bar / beats
    for i, c in enumerate(chords):
        r, *up_ = CH[c]; t0 = a + i * bar
        for k in range(beats):
            at = t0 + k * bt
            if groove == "waltz":
                bass(at, r, .11 * v) if k == 0 else [pizz(at, n, .030 * v, (-.4, .1, .4)[j]) for j, n in enumerate(up_)]
            elif groove == "sneak":                        # tiptoe bass with offbeat chords
                if k % 2 == 0:
                    bass(at, (r, r + 7 if r < 44 else r - 5)[k // 2 % 2], .10 * v)
                [pizz(at + bt / 2, n, .021 * v, (-.4, .1, .4)[j], .12) for j, n in enumerate(up_)]
                brush(at + bt / 2, .011 * v)
            elif groove == "oompah":
                if k % 2 == 0:
                    tuba(at, (r, r + 7 if r < 43 else r - 5)[k // 2 % 2], bt * .8, .085 * v)
                else:
                    [reed(at, n, bt * .35, .010 * v, (-.5, .1, .5)[j]) for j, n in enumerate(up_)]
                    brush(at, .018 * v)
                pizz(at + bt / 2, up_[k % 3] + 12, .014 * v, .3, .1)
            elif groove == "drive":                        # strings chug sixteenths
                for q in range(4):
                    s = (0, 12, 7, 12)[q]
                    pizz(at + q * bt / 4, r + 12 + s, (.034, .020, .026, .020)[q] * v, -.3 + .2 * q, .10)
                if k % 2 == 0:
                    bass(at, r, .12 * v)
    if tune:                                               # (beat position, note, length in beats)
        bt = (b - a) / len(chords) / beats
        for p, n, l in tune:
            at = a + p * bt
            if voice == "reed":
                reed(at, n, l * bt * .92, .030 * tv, -.15)
            elif voice == "bell":
                bell(at, n, .034 * tv, .25)
            else:
                pizz(at, n, .062 * tv, -.2, .24); bell(at, n + 12, .008 * tv, .3, .3)


# I. a street, a coffin cart, a wrench
strings(0, (38, 50, 57, 62), 2.2, .012, .5, 1.2); strings(1.88, (38, 57, 62, 65), 3.4, .012, .3); strings(3.98, (39, 58, 63, 67), 1.3, .013, .1, .3, 9)
section(1.88, 5.34, ("Dm", "Eb"), 4, "sneak", .8)
section(5.34, 9.08, ("Dm", "Gm", "A7"), 4, "sneak", 1., [(0, 74, .5), (.5, 73, .5), (1, 74, 1), (2, 77, 1), (3, 74, 1), (4, 79, .5), (4.5, 78, .5), (5, 79, 1), (6, 82, 1), (7, 79, 1), (8, 81, 1), (9, 79, .5), (9.5, 77, .5), (10, 76, 1), (11, 73, 1)])
riser(8.9, .9, .03); timp(9.80, .16)
section(10.98, 15.08, ("Dm", "A7", "Dm"), 4, "oompah", .95, [(0, 69, .5), (.5, 70, .5), (1, 69, .5), (1.5, 68, .5), (2, 69, 1), (3, 74, 1), (4, 73, .5), (4.5, 74, .5), (5, 73, .5), (5.5, 72, .5), (6, 73, 1), (7, 76, 1), (8, 74, .5), (8.5, 77, .5), (9, 76, .5), (9.5, 73, .5), (10, 74, 1.5)], "reed")
# II. the learned men and their fog
section(15.08, 19.08, ("F", "C", "F"), 4, "oompah", .8, [(0, 72, 1.5), (1.5, 74, .5), (2, 72, 1), (3, 69, 1), (4, 70, 1.5), (5.5, 72, .5), (6, 70, 1), (7, 67, 1), (8, 69, 1), (9, 72, 1), (10, 77, 2)], "reed", .8)
strings(19.08, (39, 45, 51, 57), 2.6, .017, .1, .5, 11, 1500, .5); timp(19.12, .13, 33)
section(21.75, 26.24, ("Gm", "Eb", "A7"), 4, "sneak", 1., [(0, 82, .5), (1, 81, .5), (2, 79, .5), (3, 78, .5), (4, 79, .5), (5, 75, .5), (6, 74, .5), (7, 75, .5), (8, 73, .5), (9, 76, .5), (10, 79, .5), (11, 81, .5)])
# III. Snow walks; the clue theme
strings(26.92, (38, 57, 62), 2.8, .012, .4)
section(29.92, 34.4, ("Dm", "Bb", "Gm", "A7"), 4, "sneak", 1.05, [(0, 74, 1), (1, 77, .5), (1.5, 76, .5), (2, 74, 1), (3, 69, 1), (4, 70, 1), (5, 74, .5), (5.5, 73, .5), (6, 70, 1), (7, 65, 1), (8, 67, 1), (9, 70, .5), (9.5, 69, .5), (10, 67, 1), (11, 74, 1), (12, 73, 1), (13, 76, 1), (14, 79, 1)])
strings(34.6, (43, 58, 62, 67), 1.8, .014, .3); bell(35.15, 74, .035, -.2); bell(35.75, 70, .03, .2)
section(36.55, 40.45, ("Dm", "A7", "Dm"), 4, "waltz", .7, [(i, n, 1) for i, n in enumerate((74, 81, 77, 81, 73, 81, 76, 81, 74, 81, 77, 86))], "bell", .8)
strings(40.45, (38, 53, 57, 62), 3.2, .012, .8, .1, 0, 1500, .9); riser(42.2, 1.72, .035)
strings(43.98, (86, 87, 93), .9, .0060, .02, .3, 13, 5200)
# IV. the towers
section(44.95, 48.05, ("Dm", "Bb", "Gm", "A7"), 2, "drive", 1.); strings(44.95, (50, 57, 62, 65), 3.0, .013, .3, .2, 0, 2200, 1.2)
section(48.05, 51.70, ("Dm", "Bb", "Gm", "A"), 2, "drive", 1.15); strings(48.05, (38, 57, 65, 74), 1.1, .019, .02); strings(49.26, (46, 58, 65, 74), .9, .017, .1); strings(50.4, (45, 57, 64, 73), 1.0, .021, .05, .5, 0, 2600)
timp(48.08, .20); timp(50.48, .17, 33)
# V. the brewery, major at last
section(51.70, 55.95, ("Dm", "Gm", "A7"), 4, "sneak", .9, [(0, 74, .5), (1, 77, .5), (2, 81, .5), (3, 80, 1), (4, 79, .5), (5, 82, .5), (6, 86, .5), (7, 85, 1), (8, 81, 1), (10, 76, 1)])
JIG = [(0, 74, .5), (.5, 78, .5), (1, 81, 1), (2, 81, .5), (2.5, 83, .5), (3, 81, 1), (4, 79, .5), (4.5, 83, .5), (5, 86, 1), (6, 83, 1), (7, 79, 1), (8, 81, .5), (8.5, 78, .5), (9, 74, 1), (10, 76, .5), (10.5, 78, .5), (11, 76, 1), (12, 73, 1), (13, 76, 1), (14, 81, 1)]
section(55.95, 61.78, ("D", "G", "D", "A"), 4, "oompah", 1., JIG, "reed", .9)
section(61.78, 68.42, ("G", "D", "A", "D"), 4, "oompah", 1., [(p, n + 5 if p < 4 else n, l) for p, n, l in JIG[:7]] + [(8, 85, 1), (9, 81, .5), (9.5, 79, .5), (10, 76, 1), (11, 81, 1), (12, 78, .5), (12.5, 81, .5), (13, 86, 1), (14, 74, 1)], "reed", .9)
# VI. the verdict
strings(68.42, (38, 50, 57, 62), 2.4, .014, .4, .3); section(68.42, 71.3, ("Dm", "Bb"), 4, "sneak", .8)
strings(71.3, (45, 57, 61, 67), 1.9, .014, .1, .1, 8, 1800, .9); riser(72.2, 1.1, .035)
timp(73.32, .22); strings(73.32, (38, 50, 57, 62, 66), 1.7, .024, .03, .7, 0, 3000)
for i, n in enumerate((62, 66, 69, 74, 78, 81)):
    reed(73.95 + .11 * i, n, .12 if i < 5 else .7, .026, .1)
section(75.1, 78.0, ("Gm", "Eb"), 4, "oompah", .75, [(0, 67, 1), (1, 70, 1), (2, 69, .5), (2.5, 67, .5), (3, 62, 1), (4, 63, 1), (5, 67, 1), (6, 66, 1), (7, 67, 1)], "reed", .8)
strings(78.0, (43, 55, 62, 67), .9, .015, .1, .2); strings(78.9, (38, 57, 62, 66), 1.2, .015, .2, .8)
for i in range(12):
    bell(78.3 + i * .12, 93 - (0, 3, 7, 10, 12, 15, 19, 22, 24, 27, 31, 34)[i], .020, .5 - .09 * i, .35)
# VII. up there, down here
section(80.12, 83.8, ("Dm", "Gm", "A7"), 4, "sneak", .85, [(4, 82, .5), (5, 86, .5), (6, 91, 1), (8, 93, .5), (9, 91, .5), (10, 88, .5), (11, 85, 1)])
strings(83.8, (38, 45, 53), 3.5, .016, .6, .3, 0, 1100, .8)
for i, n in enumerate((74, 73, 72, 70, 69, 67, 65, 64, 62, 61, 57, 50)):
    pizz(84.4 + i * .245, n - 12, .048, .3 - .05 * i, .28)
strings(87.4, (38, 50, 57, 62), 1.9, .015, .1, .1, 7, 1900, 1.); timp(87.45, .10); timp(89.36, .24, 33)
# VIII. the right angle
riser(90.0, 2.35, .040, 400, 8000); strings(90.2, (57, 64, 69), 2.0, .010, .8, .2, 0, 2500, 1.4)
for i in range(18):
    bell(90.3 + 2.0 * (i / 18) ** .85, (69, 73, 76, 81, 85, 88)[i % 6] + 12 * (i > 11), .009 + .0008 * i, -.6 + 1.2 * ((i * 7) % 18) / 18, .4)
strings(92.35, (38, 50, 57, 62, 66), 1.1, .021, .02, 1.1, 0, 2600); timp(92.35, .20); bass(92.35, 38, .13, .8)
for i, n in enumerate((74, 78, 81, 86)):
    bell(92.35 + .13 * i, n, .040, -.3 + .2 * i, 1.0)


# ------------------------------------------------------------------ foley
def noise(at, d, lo, hi, v, pan=0., a=.002):
    t = clock(d * 5); put(fx, at, v * band(t, lo, hi) * gate(t, a, d), pan)


def tone(at, f, v, d, pan=0., bend=0.):
    t = clock(5 * d); put(fx, at, v * osc(t, f * (1 + bend * np.exp(-t * 30))) * gate(t, .001, d), pan)


def whoosh(at, d, v, pan=0., lo=250, hi=2600):
    t = clock(d); u = t / d
    put(fx, at - d * .55, v * (band(t, lo, hi) * .7 + band(t, hi, hi * 2.5) * .25 * u) * np.exp(-((u - .55) / .2) ** 2), pan)


def metal(at, v, pan=0., f=420, d=.3):
    for m, g in ((1, 1), (2.76, .6), (5.4, .35), (8.9, .18), (1.51, .3)):
        tone(at, f * m, v * g, d / m ** .5, pan)
    noise(at, .008, 1500, 9000, v * .9, pan, .0005)


def wood(at, v, pan=0., f=190):
    tone(at, f, v, .045, pan, .5); tone(at, f * 2.3, v * .4, .02, pan); noise(at, .012, 300, 2600, v * .7, pan, .0006)


def boom(at, v):
    t = clock(1.6); put(fx, at, v * osc(t, 42 + 110 * np.exp(-26 * t)) * gate(t, .002, .30)); noise(at, .06, 80, 900, v * .5)


def step(at, v, pan=0.):
    noise(at, .018, 180, 1500, v, pan); tone(at, 105, v * .8, .025, pan, .4)


def creak(at, d, v, f=260, pan=0.):
    t = clock(d); r = 26 + 22 * np.sin(2 * pi * t / d * 1.3); s = np.maximum(0, osc(t, r)) ** 8 * osc(t, f * (1 + .3 * np.sin(pi * t / d))) + .3 * osc(t, r) ** 9 * band(t, 700, 2600) * .4
    put(fx, at, v * s * np.sin(pi * t / d) ** .5, pan)


def water(at, d, v, pan=0.):
    t = clock(d); env = np.minimum(1, np.minimum(t / .08, (d - t) / .2))
    put(fx, at, v * env * (.35 * band(t, 500, 2400) + .12 * band(t, 2400, 7000)), pan)
    for q in np.arange(0, d, .045):
        f = rng.uniform(500, 1500); u = clock(.05)
        put(fx, at + q + rng.uniform(0, .03), v * .5 * osc(u, f * (1 + 9 * u)) * gate(u, .003, .014), pan + rng.uniform(-.3, .3))


def bubble(at, v, f=180, pan=0.):
    t = clock(.16); put(fx, at, v * osc(t, f * (1 + 7 * t)) * gate(t, .008, .04), pan)


def ha(at, v, f, pan):                                      # one syllable of a crowd laugh
    t = clock(.17); p = np.cumsum(f * (1 + .25 * np.exp(-t / .05))) / SR
    g = (2 * (p % 1) - 1) + .35 * band(t, 900, 4000)
    s = sum(a * sosfilt(butter(1, [c * .86, c * 1.16], fs=SR, btype="band", output="sos"), g) for c, a in ((780, 1.), (1250, .7), (2600, .35)))
    put(fx, at, v * s * gate(t, .012, .055), pan)


def laugh(a, b, n, v):
    for k in range(n):
        at = a + rng.uniform(0, .45); f = rng.choice([115, 135, 160, 215, 260, 300]) * rng.uniform(.95, 1.05); pan = rng.uniform(-.8, .8)
        while at < b:
            m = rng.integers(4, 8)
            for j in range(m):
                if at < b:
                    ha(at, v * (1 - .08 * j), f * (1 - .03 * j), pan)
                at += rng.uniform(.135, .165)
            at += rng.uniform(.15, .4)


def gasp(at, v):
    for k in range(6):
        t = clock(.34); put(fx, at + rng.uniform(0, .10), v * band(t, 900 + 90 * k, 3400) * np.sin(pi * t / .34) ** 1.5, rng.uniform(-.7, .7))


def fog(a, b, v):
    t = clock(b - a); e = np.minimum(1, np.minimum(t / .4, (b - a - t) / .4))
    put(fx, a, v * e * (band(t, 60, 240) * (.7 + .3 * osc(t, .9)) + .4 * osc(t, 58 + 5 * osc(t, 3.1)) + .3 * band(t, 300, 800) * (.5 + .5 * osc(t, 1.7))))


def ambience(a, b, lo, hi, v):
    t = clock(b - a); e = np.minimum(1, np.minimum(t / .15, (b - a - t) / .15))
    for d in (-.8, .8):
        put(fx, a, v * e * band(t, lo, hi), d)


CUTS = (5.34, 6.5, 10.98, 15.08, 19.08, 21.75, 24.6, 26.92, 31.4, 36.55, 40.45, 44.95, 51.7, 53.24, 55.95, 59.55, 61.78, 63.9, 65.8, 68.42, 75.1, 78.0, 80.12, 83.8, 87.4)
for i, c in enumerate(CUTS):
    whoosh(c, .42, .020, (-1) ** i * .4)
for at, v in ((.05, .075), (1.95, .05)):                   # church bell over the roofs
    for f, g, d in ((174, 1, 1.5), (208, .55, 1.1), (262, .5, .9), (348, .6, .8), (523, .25, .45), (87, .5, 1.8)):
        tone(at, f, v * g, d, .2)
    noise(at, .02, 800, 5000, v * .3)
ambience(0, 5.34, 180, 900, .006); creak(2.0, .7, .05, 210, .2); creak(2.9, .8, .05, 240, .3)
for k in range(8):
    step(1.98 + .25 * k, .022, -.2); noise(1.95 + .24 * k, .03, 90, 500, .025, .3)
for k in range(3):
    noise(4.45 + .11 * k, .05, 700, 2600, .02, 0, .02)      # a cough and a fall
boom(5.1, .10)
wood(5.40, .05); creak(5.40, .22, .03, 420); metal(5.86, .05, .2, 700, .18); whoosh(6.62, .4, .05, .3); metal(6.90, .075, .3, 980, .6)
for k in range(4):
    step(7.62 + .40 * k, .045, -.3)
for k in range(9):
    metal(9.12 + .072 * k, .022 + .003 * (k % 3), .2, 620 + 30 * (k % 2), .04)
creak(9.15, .62, .07, 330, .2)
metal(9.80, .15, .2, 390, .5); boom(9.80, .16); noise(9.82, .25, 900, 5000, .03, .3, .03); whoosh(9.98, .5, .05, .4); metal(10.42, .03, .5, 510, .2)
gasp(10.05, .035)
laugh(11.7, 13.1, 3, .035); laugh(13.24, 14.95, 9, .050)
for k in range(3):
    wood(15.75 + .48 * k, .02, .2, 240)
wood(18.35, .06, -.2, 420); wood(18.75, .06, -.2, 420); wood(19.0, .04, -.2, 420)
fog(19.0, 21.8, .040); gasp(19.55, .03)
for k in range(46):                                         # brazier
    noise(21.75 + 2.8 * rng.random(), .004 + .01 * rng.random(), 900, 7000, .03 * rng.random() + .008, -.5, .0005)
ambience(21.75, 24.6, 90, 420, .014)
for k in range(5):
    metal(22.0 + .55 * k, .010, .5, 1900, .08)
for k in range(2):
    noise(24.05 + .16 * k, .05, 600, 2300, .03, .1, .02)
for i, s in enumerate((24.72, 24.85, 24.98, 25.1, 25.2, 25.38, 25.55, 25.62, 25.78, 25.95, 26.05)):
    wood(s, .075, (-1) ** i * .5, 150 + 12 * (i % 4)); noise(s, .03, 150, 1200, .03, (-1) ** i * .5)
wood(26.22, .17, 0, 120); boom(26.22, .13); metal(26.40, .03, .1, 900, .1)
fog(26.4, 29.9, .026)
for k in range(4):
    step(27.0 + .37 * k, .04, 0)
for k in range(4):
    step(29.98 + .37 * k, .05, .1)
metal(30.15, .012, .4, 1500, .1)
for k in range(6):
    step(31.45 + .425 * k, .026, 0)
ambience(29.92, 33.95, 200, 700, .004)
for a in (33.97, 34.08, 34.19, 34.30):
    wood(a, .10, .1, 175)
creak(34.42, .3, .06, 300, .1)
t_ = clock(1.6); put(fx, 35.0, .014 * band(t_, 1800, 7000) * np.minimum(1, np.minimum(t_ / .2, (1.6 - t_) / .2)))
for a in (37.02, 37.36, 37.70, 38.02, 38.30, 38.56, 38.82, 39.08, 39.34, 39.62):
    t = clock(.17); put(fx, a, .038 * band(t, 1500, 5200) * np.sin(pi * t / .17) ** .7 * (.7 + .3 * osc(t, 47)), .1); noise(a, .006, 400, 2000, .03, .1)
for k in range(7):
    wood(40.5 + .5 * k, .012, .6, 1500 if k % 2 else 1200)   # mantel clock
creak(42.15, .3, .03, 180)
for k in range(14):                                         # ice
    metal(43.95 + .55 * rng.random() ** 1.5, .010 + .012 * rng.random(), rng.uniform(-.6, .6), rng.uniform(1900, 4200), .06)
noise(43.95, .12, 2500, 9000, .05); boom(43.95, .10)
for a in (44.28, 44.42, 44.72, 44.86):
    tone(a, 52, .14, .06, 0, .5)
for k in range(26):
    wood(45.32 + 1.2 * k / 26, .020 + .0012 * k, rng.uniform(-.7, .7), 95 + 3.5 * k); noise(45.32 + 1.2 * k / 26, .02, 90, 700, .018)
boom(46.5, .16)
metal(48.12, .10, 0, 330, .5); boom(48.10, .20)
water(49.26, .85, .05, .1); water(50.1, 1.5, .012)
boom(50.5, .16)
tone(52.35, 620, .030, .09, -.5, -.3); tone(52.47, 930, .030, .14, -.5, -.3)
ambience(55.95, 61.78, 120, 700, .008); ambience(63.9, 68.42, 120, 700, .008)
for k in range(9):
    bubble(56.0 + .62 * k + .2 * rng.random(), .025, rng.uniform(140, 260), rng.uniform(-.6, .6))
for k in range(22):                                         # the workers cheer
    at = 57.95 + .9 * rng.random(); f = rng.choice([150, 190, 240]); t = clock(.35)
    p = np.cumsum(f * (1 + .3 * np.sin(pi * t / .35))) / SR
    put(fx, at, .012 * low((2 * (p % 1) - 1), 1500) * np.sin(pi * t / .35), rng.uniform(-.8, .8))
bell_ = [tone(58.08 + .07 * i, f, .024, .22, .2) for i, f in enumerate((880, 1109, 1319, 1760))]
noise(60.1, .16, 1800, 6500, .014, .3, .05); noise(60.75, .10, 500, 1800, .02, 0, .03)
for k in range(5):
    step(61.9 + .33 * k, .03, -.1)
water(61.8, 2.1, .014, .5)
for f, g in ((2350, 1), (3620, .7), (5230, .5), (1480, .4)):
    tone(64.92, f, .045 * g, .30, 0)
noise(64.92, .006, 3000, 12000, .05); noise(65.0, .35, 3500, 9000, .012, 0, .05)
for k in range(5):
    creak(65.92 + .24 * k, .2, .045, 300 + 20 * (k % 2), .4)
water(65.9, .5, .03); water(66.7, 1.5, .016)
t = clock(.72); put(fx, 70.26, .05 * band(t, 900, 5200) * np.sin(pi * t / .72) ** .6 * (.6 + .4 * band(t, 14, 40).clip(-1, 1))); wood(70.97, .06, 0, 140)
noise(71.36, .05, 200, 900, .03)
for k in range(6):
    metal(72.72 + .1 * k, .018, .2, 560, .04)
creak(72.7, .58, .07, 290, .2); metal(73.32, .16, .2, 370, .6); boom(73.32, .20); whoosh(73.7, .5, .05, .3); gasp(73.6, .035)
fog(75.1, 78.0, .022)
for k in range(24):
    wood(78.35 + 1.35 * k / 24, .026, rng.uniform(-.7, .7), 190 - 4 * k); noise(78.35 + 1.35 * k / 24, .02, 90, 500, .012)
whoosh(80.9, .35, .03); gasp(81.7, .030)
whoosh(85.0, 1.1, .05, 0, 120, 1100)
for k in range(26):                                         # sewage creeps, then drips into the well
    bubble(84.8 + 2.5 * k / 26, .040 + .001 * k, rng.uniform(80, 170), -.5 + .8 * k / 26)
ambience(84.6, 87.4, 70, 320, .018); water(86.05, 1.3, .030, .3)
for a, v in ((87.75, .04), (88.15, .05), (88.55, .06), (88.9, .10), (89.12, .10)):
    noise(a, .02, 700, 7000, v, rng.uniform(-.5, .5), .0005); noise(a + .02, .06, 150, 900, v * .7)
boom(89.36, .26)
for k in range(24):
    a = 89.36 + .8 * rng.random() ** 1.3; wood(a, .06 * rng.random() + .02, rng.uniform(-.8, .8), rng.uniform(70, 160)); noise(a, .05, 120, 1400, .035, rng.uniform(-.8, .8))
for k in range(16):
    wood(91.75 + .6 * (k / 16) ** 1.4, .012 + .001 * k, rng.uniform(-.7, .7), 600 + 40 * k)
wood(92.35, .11, 0, 160); metal(92.37, .04, 0, 700, .7); boom(92.35, .16)


# ------------------------------------------------------------------ mix
def reverb(x, sec, wet, lp=5000):
    t = clock(sec); o = x.copy()
    for c in (0, 1):
        ir = low(rng.normal(size=len(t)) * np.exp(-t * 6.9 / sec), lp); ir /= np.sqrt((ir ** 2).sum())
        o[:, c] += wet * fftconvolve(x[:, c], ir)[:N]
    return o


def meter(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                       input=x.astype("<f4").tobytes(), capture_output=True, check=True).stderr.decode()
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])


def main():
    vo = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(P / "voice.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), "<f4").astype(float)
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    vo = sosfilt(butter(2, 75, fs=SR, btype="high", output="sos"), vo)
    e = np.sqrt(np.maximum(0, uniform_filter1d(vo ** 2, 1440))) + 1e-6; th = 10 ** (-24 / 20)      # gentle 2:1 levelling
    vo = vo * np.minimum(1, (th / e) ** .5)
    v2 = np.repeat(vo[:, None], 2, 1); lv = meter(v2)[0]; v2 *= 10 ** ((-15.2 - lv) / 20)
    mu, sx = reverb(music, 1.6, .22), reverb(fx, .8, .16)
    act = np.sqrt(np.maximum(0, uniform_filter1d(v2[:, 0] ** 2, 4800))); act = np.clip(act / .10, 0, 1)
    act = uniform_filter1d(maximum_filter1d(act, 14400), 9600)                       # duck under speech, open in the gaps
    lm, lf = meter(mu)[0], meter(sx)[0]
    mu *= 10 ** ((-25.5 - lm) / 20) * (1.35 - .35 * act)[:, None]
    sx *= 10 ** ((-25.0 - lf) / 20) * (1.15 - .25 * act)[:, None]
    x = v2 + mu + sx
    x[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None] ** .7
    g = 0.
    for _ in range(5):
        y = x * 10 ** (g / 20); c = 10 ** (-1.9 / 20)
        need = np.minimum(1, c / (maximum_filter1d(np.abs(y).max(1), 481) + 1e-9)); y = y * uniform_filter1d(need, 481)[:, None]
        l, p = meter(y)
        if abs(l + 14) < .1:
            break
        g += -14 - l
    out = P / "out"; out.mkdir(exist_ok=True)
    write(out / "mix.wav", SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    print(f"mix {l:.1f} LUFS, peak {p:.1f} dBTP | voice {meter(v2)[0]:.1f} music {meter(mu)[0]:.1f} fx {meter(sx)[0]:.1f}")


if __name__ == "__main__":
    main()
