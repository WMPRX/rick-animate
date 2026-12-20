import re
import shutil
import subprocess
from math import ceil, pi, sin

import numpy as np
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    from imageio_ffmpeg import get_ffmpeg_exe

    return get_ffmpeg_exe()


def _meter(inputs, pcm=None):
    cmd = [
        ffmpeg(),
        "-hide_banner",
        "-nostats",
        "-xerror",
        *inputs,
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    report = subprocess.run(cmd, input=pcm, capture_output=True, check=True).stderr.decode(errors="replace")
    lufs = float(re.findall(r"I:\s+(-?[.\d]+) LUFS", report)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", report)[-1])
    if not np.isfinite(peak):
        raise ValueError("No audible programme")
    return lufs, peak


def mix(scene, voice, frames, path):
    sr = 48000
    rng = np.random.default_rng(1408)
    r = rng.uniform
    out = np.zeros((round(scene.length * scene.fps) * (sr // scene.fps), 2))

    def clock(sec):
        return np.arange(int(sr * sec)) / sr

    def band(t, lo, hi):
        s = sosfilt(butter(2, [lo, hi], fs=sr, btype="band", output="sos"), rng.normal(size=len(t)))
        return s / s.std()

    def osc(t, f):
        return np.sin(np.cumsum(np.broadcast_to(f, t.shape)) * 2 * pi / sr)

    def gate(t, a, d):
        return (1 - np.exp(-t / a)) * np.exp(-t / d)

    def put(at, s, pan=0):
        i = round(sr * at)
        j = min(len(out) - i, len(s))
        if j <= 0 or i + j <= 0:
            return
        q = s[:j, None] * np.sqrt([0.5 - 0.46 * pan, 0.5 + 0.46 * pan])
        out[max(i, 0) : i + j] += q[max(-i, 0) :]

    def rush(at, sec, lo, hi, vol, pan, a=0.009):
        t = clock(sec * 5)
        put(at, vol * band(t, lo, hi) * gate(t, a, sec), pan)

    def passing(at, dur, pitch, vol):
        t = clock(dur)
        u = t / dur
        swoosh = band(t, 90, pitch) * 0.76 + band(t, pitch, 3900) * 0.195 + 0.22 * osc(t, 353 - 237 * u)
        env = np.exp(-(((u - 0.51) / 0.218) ** 2))
        for d in (-1, 1):
            put(at - dur / 2, vol * env * swoosh * (0.5 + d * (u - 0.5)), d)

    def note(at, f, v, d=0.097, pan=0):
        t = clock(6 * d)
        p = osc(t, f * (1 + 0.013 * np.exp(-66 * t))) + 0.35 * osc(t, 2.01 * f) + 0.14 * osc(t, 3.98 * f)
        put(at, p * v * gate(t, 0.003, d), pan)

    def thump(at, v):
        t = clock(1.8)
        put(at, v * (osc(t, 49 + 181 * np.exp(-27 * t)) + 0.32 * band(t, 32, 237)) * gate(t, 0.0013, 0.264))
        rush(at, 0.082, 143, 4056, v * 0.46, 0, 0.001)
        rush(at + 0.11, 0.29, 63, 899, v * 0.26, -0.37, 0.016)
        rush(at + 0.32, 0.227, 123, 1367, v * 0.15, 0.6, 0.046)

    def click(at, v=0.058, pan=0):
        note(at, 305, v, 0.032, pan)
        note(at, 1323, v * 0.35, 0.021, pan)
        rush(at, 0.017, 579, 4648, v * 0.69, pan, 0.0009)

    for at, cue in scene.cues:
        if cue in ("splash","drip"):
            v=.081 if cue=="splash" else .032
            rush(at,.24,130,1160,v,0,.028)
            rush(at+.035,.42,1450,7600,.46*v,-.26,.016)
            for j in range(60):
                dt=r(0,1.01)
                f=r(354,2200)
                t=clock(.084)
                put(at+dt,v*.34*osc(t,f*(1+.71*t/.084))*gate(t,.002,.014)*np.exp(-1.8*dt),r(-.84,.84))
                rush(at+dt,.019,1253,7814,.14*v,r(-.68,.68))
        elif cue=="rope":
            rush(at,.142,483,3906,.029,-.09,.05)
            rush(at+.1,.21,105,644,.027,.15,.07)
        elif cue == "step":
            click(at, 0.04)
            rush(at + 0.013, 0.044, 138, 1275, 0.039, 0.41)
        elif cue == "click":
            click(at)
        elif cue == "pass":
            passing(at, 0.76, 1124, 0.049)
        elif cue == "thump":
            thump(at, 0.156)
        elif cue == "chime":
            for f in (1643, 2537, 4813):
                note(at, f, 0.018, 0.081, 0.31)
        elif cue == "wind":
            for d in (-1, 1):
                rush(at, 1.56, 108, 975, 0.012, d, 0.25)
        elif cue == "ski":
            for d in (-1, 1):
                t = clock(2.4)
                h = 0.018 * band(t, 397, 1291) + 0.016 * band(t, 1606, 7227) + 0.007 * band(t, 6232, 11830)
                e = np.sin(pi * t / 2.4) ** 1.1 * (0.7 + 1.06 * np.exp(-(((t - 1.6) / 0.28) ** 2)))
                put(at, h * e * (1 + 0.31 * band(t, 27, 83)), d)
        elif cue == "crack":
            for i in range(34):
                dt = 0 if i == 0 else r(0.022, 0.69)
                pan = sin(dt * 24) * 0.88
                v = 0.097 if not i else r(0.006, 0.039)
                rush(at + dt, 0.022, 1172, 9237, v, pan, 0.0004)
                rush(at + dt, 0.062, 172, 1112, v * 0.92, pan, 0.0008)
                t = clock(0.18)
                put(at + dt, osc(t, r(370, 816) * np.exp(-8 * t)) * v * gate(t, 0.001, 0.031), pan)
        elif cue == "rumble":
            for d in (-1, 1):
                t = clock(3.68)
                env = np.interp(
                    t,
                    [0, 0.4, 0.65, 1.34, 1.81, 2.24, 2.72, 2.97, 3.55],
                    [0, 0.21, 0.76, 1.23, 0.87, 0.49, 0.9, 0.29, 0],
                )
                snow = (
                    0.045 * band(t, 33, 92)
                    + 0.023 * band(t, 93, 298)
                    + 0.012 * band(t, 310, 910)
                    + 0.006 * band(t, 2107, 6729)
                )
                put(at, env * snow * (1 + 0.16 * band(t, 11, 32)), d)
                for i in range(18):
                    rush(at + r(0.27, 1.76), r(0.043, 0.16), 57, 230, r(0.009, 0.058), d)
        else:
            raise ValueError(f"Unknown sound cue: {cue}")
    for dt, g in [(0.067, 0.098), (0.139, 0.086), (0.231, 0.039)]:
        i = int(sr * dt)
        out[i:] += out[:-i, ::-1] * g
    foley=out.copy()*.55
    out.fill(0)
    # Piano, felted mallets, two string voices and a pulse. D minor to F major.
    hz=lambda n:440*2**((n-69)/12)
    def piano(at,n,v,d,pan):
        t=clock(4*d)
        f=hz(n)
        sound=np.zeros(len(t))
        for harm,gain in [(1.,1.),(2.002,.46),(3.006,.17),(4.012,.09),(5.02,.04)]:
            a=f*harm*t*2*pi
            sound += gain*(np.sin(a)+.38*np.sin(a*1.0017))*np.exp(-t*(1+harm*.47)/d)
        put(at,v*sound*(1-np.exp(-t/.005)),pan)
    chords=[(38,57,62,65,69),(34,53,58,62,69),(41,57,60,65,69),(36,55,60,64,67),(31,55,58,62,65),(33,52,57,61,64)]
    seq=[0,1,4,5,0,1,4,5,0,0,1,1,4,5,0,1,4,5,0,1,4,1,2,3,0,1,2,3,0,1,4,3,2,1,4,0,5,1,2,3]
    for bar,idx in enumerate(seq):
        at=2.33*bar
        if at>91:break
        chord=chords[idx]
        volume=(.7 if 35<at<39 or 83<at<86 else 1.)
        for j,n in enumerate(chord[:4]):
            t=clock(3.29)
            v=.0097*volume*(1.64 if j==0 else .76)
            f=hz(n)
            phase=2*pi*f*t+.031*np.sin(2*pi*4.61*t)
            tone=np.sin(phase)+.47*np.sin(phase*1.0032)+.31*np.sin(phase*2.001)+.16*np.sin(phase*3)
            env=np.minimum(1,t/.54)*np.minimum(1,(3.29-t)/1.01)
            put(at,tone*env*v,[-.11,-.52,.54,.13][j])
        for j,k in enumerate([[2,4,3,1],[3,2,1,2],[4,1,2,3],[3,1,2,1]][bar%4]):
            if (j%2 and (at>84 or 37<at<45 or at<9)) or at+2.33*j/4>90.8:continue
            piano(at+2.33*j/4,chord[k]+(12 if j==0 and bar%4==0 else 0),(.014 if j==0 else .008)*volume,1.02,.34 if j%2 else -.27)
        if 26<at<36 or 43<at<60:
            for j in range(4):
                t=clock(.54)
                put(at+j*.5825,.024*osc(t,hz(chord[0])+31*np.exp(-24*t))*gate(t,.007,.178))
    piano(89.31,65,.017,1.51,.13)
    piano(89.53,72,.012,1.66,-.33)
    for dt,g in [(.18,.14),(.32,.105),(.51,.07),(.72,.035)]:
        idx=round(dt*sr)
        out[idx:]+=out[:-idx,::-1]*g
    out[-sr*2:]*=np.linspace(1.,0.,sr*2)[:,None]
    out*=scene.music
    out+=foley
    cmd = [
        ffmpeg(),
        "-v",
        "error",
        "-i",
        str(voice),
        "-ss",
        str(scene.audio_start),
        "-t",
        str(scene.length),
        "-ac",
        "1",
        "-ar",
        str(sr),
        "-f",
        "f32le",
        "-",
    ]
    vo = np.frombuffer(subprocess.check_output(cmd), "<f4")[: len(out)]
    out[: len(vo)] += vo[:, None]
    out = out[frames.start * (sr // scene.fps) : frames.stop * (sr // scene.fps)]
    fade = min(2400, len(out))
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    # Limiting a very dynamic voice can pull the whole mix below target.
    for attempt in range(3):
        level, _ = _meter(["-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-"], out.astype("<f4").tobytes())
        if attempt and abs(level + 14) <= 0.5:
            break
        if level > -70:
            out *= 10 ** ((-14 - level) / 20)
        peaks = maximum_filter1d(np.max(abs(out), axis=1), 1201)
        out *= uniform_filter1d(np.minimum(1, 0.75 / np.maximum(peaks, 0.0001)), 741)[:, None]
    write(path, sr, (out * 32767).astype("<i2"))
