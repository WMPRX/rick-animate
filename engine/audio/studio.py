"""A small sound stage: instruments, a chord-chart accompanist, foley and the final mix.

    from types import SimpleNamespace
    from engine.audio.studio import studio
    S = studio(94.6, seed=7)
    S.section(0, 4, ("Dm", "A7"), 4, "sneak"); S.boom(3.2, .2); S.step(1.1, .04)
    S.mixdown("voice.mp3", "out/mix.wav")

Times are seconds. v is a linear level, pan runs from -1 to 1, notes are MIDI numbers. Grooves: waltz, sneak, oompah, drive."""
import re
import subprocess
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, sosfilt

from . import ffmpeg


def studio(length, seed=1):
    """Return every tool as an attribute. The same seed and calls give the same audio."""
    SR, LEN = 48000, float(length)
    if not 0 < LEN <= 1800:
        raise ValueError("Use a length in seconds between 0 and 1800")
    N = round(SR * LEN)
    rng = np.random.default_rng(seed)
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

    # ------------------------------------------------------------------ mix
    def reverb(x, sec, wet, lp=5000):
        t = clock(sec); o = x.copy()
        for c in (0, 1):
            ir = low(rng.normal(size=len(t)) * np.exp(-t * 6.9 / sec), lp); ir /= np.sqrt((ir ** 2).sum())
            o[:, c] += wet * fftconvolve(x[:, c], ir)[:N]
        return o


    def meter(x):
        r = subprocess.run([ffmpeg(), "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                           input=x.astype("<f4").tobytes(), capture_output=True, check=True).stderr.decode()
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", r)[-1])


    def mixdown(voice, out):
        vo = np.frombuffer(subprocess.check_output([ffmpeg(), "-v", "error", "-i", str(voice), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]), "<f4").astype(float)
        vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
        vo = sosfilt(butter(2, 75, fs=SR, btype="high", output="sos"), vo)
        e = np.sqrt(np.maximum(0, uniform_filter1d(vo ** 2, 1440))) + 1e-6; th = 10 ** (-24 / 20)      # gentle 2:1 levelling
        vo = vo * np.minimum(1, (th / e) ** .5)
        v2 = np.repeat(vo[:, None], 2, 1); lv = meter(v2)[0] if np.abs(vo).max() > 1e-5 else -15.2; v2 *= 10 ** ((-15.2 - lv) / 20)  # silent track stays silent
        mu, sx = reverb(music, 1.6, .22), reverb(fx, .8, .16)
        act = np.sqrt(np.maximum(0, uniform_filter1d(v2[:, 0] ** 2, 4800))); act = np.clip(act / .10, 0, 1)
        act = uniform_filter1d(maximum_filter1d(act, 14400), 9600)                       # duck under speech, open in the gaps
        lm, lf = meter(mu)[0] if mu.any() else 0., meter(sx)[0] if sx.any() else 0.
        mu *= 10 ** ((-25.5 - lm) / 20) * (1.35 - .35 * act)[:, None]
        sx *= 10 ** ((-25.0 - lf) / 20) * (1.15 - .25 * act)[:, None]
        x = v2 + mu + sx
        if np.abs(x).max() < 1e-5:
            raise ValueError("No audible programme")
        x[-int(.5 * SR):] *= np.linspace(1, 0, int(.5 * SR))[:, None] ** .7
        g = 0.
        for _ in range(5):
            y = x * 10 ** (g / 20); c = 10 ** (-1.9 / 20)
            need = np.minimum(1, c / (maximum_filter1d(np.abs(y).max(1), 481) + 1e-9)); y = y * uniform_filter1d(need, 481)[:, None]
            l, p = meter(y)
            if abs(l + 14) < .1:
                break
            g += -14 - l
        out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
        write(out, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
        print(f"mix {l:.1f} LUFS, peak {p:.1f} dBTP | voice {meter(v2)[0]:.1f} music {meter(mu)[0]:.1f} fx {meter(sx)[0]:.1f}")

    return SimpleNamespace(**{k: v for k, v in locals().items() if k not in ("length", "seed")})
