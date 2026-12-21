"""Render and cut HAYALET ORDU.

python build.py frames DIR WIDTH INNER [shot ...]   draw raw shots; start several copies, they share the work
python build.py cut    DIR WIDTH MIX.wav OUT.mp4    shake, viewfinder, transitions, captions, encode
"""
import json
import os
import subprocess
import sys
from functools import lru_cache
from math import exp, sin
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
FPS = 30


# ------------------------------------------------------------------ frames
def frames(folder, width, inner, only):
    os.environ["INNER"] = str(inner)
    import scene as S
    from engine.audio import ffmpeg
    from engine.renderer import Renderer
    folder.mkdir(parents=True, exist_ok=True)
    r = None
    for s in S.shots:
        out = folder / f"{s.name}.mkv"
        if (only and s.name not in only) or out.exists():
            continue
        lock = folder / f"{s.name}.lock"
        try:
            lock.mkdir()
        except FileExistsError:
            continue
        r = r or Renderer(S.scene, width, [])
        tmp = folder / f"{s.name}.part.mkv"
        p = subprocess.Popen([ffmpeg(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "bgr24", "-s", f"{r.w}x{r.h}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "ultrafast", "-qp", "8", "-pix_fmt", "yuv444p", "-threads", "1", str(tmp)], stdin=subprocess.PIPE)
        for f in S.scene.frames(s.name):
            p.stdin.write(r.draw(f, still=True).tobytes())
        p.stdin.close()
        if p.wait():
            raise SystemExit(f"encode failed: {s.name}")
        tmp.rename(out)
        lock.rmdir()
        print(s.name, flush=True)


# ------------------------------------------------------------------ cut
KNOCKS = ((6.30, .55, .012), (14.24, .80, .026), (23.16, .25, .007), (29.95, .25, .007), (53.55, 2.2, .0045), (56.5, 2.3, .003),
          (67.62, .18, .007), (68.02, .18, .007), (68.45, .22, .009), (70.0, 1.6, .003), (78.45, 1.5, .0025))
WHIPS = {"kantar": 1, "dizi": -1, "tarla": 1, "karargah": -1, "sevk": 1, "cetele": -1}
MELTS = {"eve": 9, "camur": 9, "golge": 8}
FLASH = (14.24, 27.66)
SNAPS = (49.80, 50.33)
# captions dodge the lettering inside the picture
PLACE = {"tasi": .80, "son": .80, "kadran": .845, "binyuz": .175, "not": .115, "igneler": .80, "cetele": .80, "foto": .80, "harita": .80, "amblem": .80}


def shake(im, t):
    x = y = z = 0.0
    h, w = im.shape[:2]
    for at, d, a in KNOCKS:
        u = (t - at) / d
        if 0 <= u < 1:
            g = a * (exp(-3.2 * u) if d < 1 else max(0, sin(3.14159 * u)) ** .5)
            x += g * sin(t * 97 + 1) * w * .9
            y += g * sin(t * 121) * w
            z = max(z, 2.2 * g)
    if not z:
        return im
    s = 1 + z
    M = np.float32([[s, 0, w / 2 * (1 - s) + x], [0, s, h / 2 * (1 - s) + y]])
    return cv.warpAffine(im, M, (w, h), flags=cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)


def whip(im, u, d):
    """u 0..1 is how far this frame is thrown sideways."""
    h, w = im.shape[:2]
    k = max(3, int(w * .22 * u)) | 1
    im = cv.blur(im, (k, 1))
    return cv.warpAffine(im, np.float32([[1, 0, d * w * .30 * u * u], [0, 1, 0]]), (w, h), borderMode=cv.BORDER_REFLECT)


@lru_cache(4)
def reticle(w, h):
    from atlas import letters
    S = 2
    a = Image.new("RGBA", (w * S, h * S))
    d = ImageDraw.Draw(a)
    W, H = w * S, h * S
    c, k = (255, 250, 232, 235), max(2, int(.0045 * W))
    m, L = .085 * W, .13 * W
    x0, y0, x1, y1 = m, .13 * H, W - m, .87 * H
    for X, Y, i, j in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line((X, Y, X + i * L, Y), fill=c, width=k)
        d.line((X, Y, X, Y + j * L), fill=c, width=k)
    cx, cy = W / 2, H * .45
    q = .15 * W
    d.ellipse((cx - q, cy - q, cx + q, cy + q), outline=c, width=k)
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line((cx + i * q * .55, cy + j * q * .55, cx + i * q * 1.5, cy + j * q * 1.5), fill=c, width=k)
    for i in range(-6, 7):
        d.line((x1 - .03 * W, cy + i * .03 * H, x1, cy + i * .03 * H), fill=c, width=max(1, k // 2))
    letters(d, (x0 + .03 * W, y0 + .045 * W), "KEŞİF 07", int(.050 * W), fill=c, anchor="lm")
    a = a.resize((w, h), Image.LANCZOS)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot((xx - w / 2) / (.80 * w), (yy - h / 2) / (.62 * h))
    vig = 1 - .72 * np.clip((r - .62) / .38, 0, 1) ** 1.4
    return np.asarray(a).astype("f4"), vig[..., None].astype("f4")


def viewfinder(im):
    h, w = im.shape[:2]
    a, vig = reticle(w, h)
    im = im * vig
    k = a[..., 3:] / 255
    return (im * (1 - k) + a[..., 2::-1] * k).astype("u1")


def photo(im, age, tilt):
    """The frozen reconnaissance print."""
    h, w = im.shape[:2]
    g = cv.cvtColor(im, cv.COLOR_BGR2GRAY).astype("f4") / 255
    g = np.clip((g - .5) * 1.25 + .56, 0, 1)
    pic = np.stack((g * 205 + 18, g * 226 + 16, g * 240 + 14), 2)
    b = int(.035 * w)
    pic[:b], pic[-b:], pic[:, :b], pic[:, -b:] = (232, 243, 248), (232, 243, 248), (232, 243, 248), (232, 243, 248)
    s = .84 + .10 * exp(-age * 16)
    M = cv.getRotationMatrix2D((w / 2, h / 2), tilt, s)
    M[1, 2] -= .02 * h
    bg = cv.GaussianBlur(im, (0, 0), w * .02).astype("f4") * .28
    a = cv.warpAffine(np.ones((h, w), "f4"), M, (w, h), flags=cv.INTER_LINEAR)
    sh = cv.GaussianBlur(np.roll(a, int(.014 * h), 0), (0, 0), w * .014)
    bg *= (1 - .55 * sh)[..., None]
    p = cv.warpAffine(pic, M, (w, h), flags=cv.INTER_LINEAR)
    out = bg * (1 - a[..., None]) + p
    return np.clip(out + 255 * max(0, 1 - age * 9), 0, 255).astype("u1")


@lru_cache(256)
def label(text):
    from atlas import letters
    from engine.export import _font
    size, st = 230, 24
    W = int(_font(size).getlength(text)) + 160
    a = Image.new("RGBA", (W, 440))
    d = ImageDraw.Draw(a)
    letters(d, (W / 2, 290), text, size, fill="#ffffff", anchor="ms", stroke_width=st, stroke_fill="#130d1c")
    # solid drop edge
    al = np.asarray(a)[..., 3]
    low = np.zeros_like(al)
    low[14:] = al[:-14]
    base = np.zeros((440, W, 4), "f4")
    base[..., :3] = (19, 13, 28)
    base[..., 3] = np.maximum(low, al)
    top = np.asarray(a).astype("f4")
    k = top[..., 3:] / 255
    out = np.concatenate((base[..., :3] * (1 - k) + top[..., :3] * k, base[..., 3:]), 2)
    x = np.where(al.max(0) > 0)[0]
    return out[:, max(0, x[0] - 2):x[-1] + 3]


def groups():
    """captions.txt holds the line breaks; the times come from the locked voice."""
    words = json.loads((HERE / "words.json").read_text(encoding="utf-8"))
    g, i = [], 0
    for part in (HERE / "captions.txt").read_text(encoding="utf-8").replace("\n", "|").split("|"):
        ws = part.split()
        if not ws:
            continue
        got = [w["w"].strip().rstrip(".,;") for w in words[i:i + len(ws)]]
        assert got == ws, (got, ws)
        g.append(dict(w=" ".join(ws), s=words[i]["s"], e=words[i + len(ws) - 1]["e"]))
        i += len(ws)
    assert i == len(words)
    for a, b in zip(g, g[1:]):
        a["until"] = b["s"] if b["s"] - a["e"] < .45 else a["e"] + .30
    g[-1]["until"] = g[-1]["e"] + .25
    return g


def caption(im, t, G, y):
    g = next((g for g in reversed(G) if g["s"] <= t + .016), None)
    if g is None or t >= g["until"]:
        return
    a = label(g["w"])
    h, w = im.shape[:2]
    dt = t - g["s"]
    pop_ = .82 + .24 * min(1, max(0, dt + .02) / .07) - .06 * min(1, max(0, dt - .05) / .07)
    s = min(.000495 * w, .86 * w / a.shape[1]) * pop_
    b = cv.resize(a, None, fx=s, fy=s, interpolation=cv.INTER_AREA)
    H, W = b.shape[:2]
    x, y = (w - W) // 2, int(y * h) - H // 2
    roi = im[y:y + H, x:x + W]
    k = b[..., 3:] / 255
    roi[:] = (roi * (1 - k) + b[..., 2::-1] * k).astype("u1")


def read(path, w, h):
    from engine.audio import ffmpeg
    raw = subprocess.run([ffmpeg(), "-loglevel", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "u1").reshape(-1, h, w, 3)


def cut(folder, w, audio, out, part=None):
    import scene as S
    from engine.audio import ffmpeg
    h = w * 16 // 9
    G = groups()
    k, n = part or (1, 1)
    ids = range(len(S.shots) * (k - 1) // n, len(S.shots) * k // n)
    cmd = [ffmpeg(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pixel_format", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium" if w >= 1080 else "veryfast", "-crf", "19", "-g", "60", "-bf", "2", "-threads", "2",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    count = 0
    for i in ids:
        s = S.shots[i]
        ims = read(folder / f"{s.name}.mkv", w, h)
        fr = S.scene.frames(s.name)
        assert len(ims) == len(fr), (s.name, len(ims), len(fr))
        nxt = S.shots[i + 1].name if i + 1 < len(S.shots) else ""
        prev = read(folder / f"{S.shots[i - 1].name}.mkv", w, h)[-1] if s.name in MELTS else None
        frozen = {}
        for j, f in enumerate(fr):
            t = f / FPS
            im = ims[j]
            if s.name == "vizor":
                q = [x for x in SNAPS if t >= x - .01]
                if q:
                    im = frozen.setdefault(q[-1], im)
                    im = photo(im, t - q[-1], -2.6 if len(q) == 1 else 2.2)
                else:
                    im = viewfinder(im)
            im = shake(im, t)
            if nxt in WHIPS and len(fr) - j <= 3:
                im = whip(im, (4 - len(fr) + j) / 3, WHIPS[nxt])
            if s.name in WHIPS and j < 4:
                im = whip(im, (4 - j) / 5, -WHIPS[s.name])
            if prev is not None and j < MELTS[s.name]:
                u = (j + 1) / (MELTS[s.name] + 1)
                u = u * u * (3 - 2 * u)
                im = cv.addWeighted(im, u, prev, 1 - u, 0)
            for x in FLASH:
                if 0 <= t - x + .01 < .10:
                    im = cv.addWeighted(im, 1, np.full_like(im, 255), .42 * (1 - (t - x + .01) / .10), 0)
            im = np.array(im)
            caption(im, t, G, PLACE.get(s.name, .705))
            p.stdin.write(im.tobytes())
            count += 1
    p.stdin.close()
    if p.wait():
        raise SystemExit("encode failed")
    return count


def main():
    cmd, folder, *a = sys.argv[1:]
    folder = Path(folder)
    if cmd == "frames":
        return frames(folder, int(a[0]), int(a[1]), a[2:])
    from engine.audio import ffmpeg
    w, audio, out = int(a[0]), a[1], Path(a[2])
    if len(a) > 3:
        k, n = map(int, a[3].split("/"))
        cut(folder, w, audio, folder / f"cut{k}.mp4", (k, n))
        return
    n = 4
    ps = [subprocess.Popen([sys.executable, __file__, "cut", str(folder), str(w), audio, str(out), f"{k}/{n}"]) for k in range(1, n + 1)]
    if any([p.wait() for p in ps]):
        raise SystemExit("cut failed")
    (folder / "cuts.txt").write_text("".join(f"file 'cut{k}.mp4'\n" for k in range(1, n + 1)))
    subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-f", "concat", "-i", str(folder / "cuts.txt"), "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(out)], check=True)


if __name__ == "__main__":
    main()
