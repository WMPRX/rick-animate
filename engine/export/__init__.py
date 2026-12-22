from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ..core import ease


def _font(size):
    font = ImageFont.truetype(str(Path(__file__).parents[1] / "fonts" / "Fredoka.ttf"), size)
    font.set_variation_by_name("Bold")
    return font


def draw_text(draw, xy, text, font, fill, stroke_width=0, stroke_fill=None, anchor="la"):
    """Fredoka has no s-cedilla, and shapers drop its mark beside the letter. Centre the mark under the s."""
    plain = text.replace("ş", "s").replace("Ş", "S")
    x = xy[0] - {"l": 0, "m": 0.5, "r": 1}[anchor[0]] * font.getlength(plain)
    parts = [((x, xy[1]), plain)]
    mark = font.getbbox("¸", anchor="ls")
    drop = font.getbbox("x", anchor="l" + anchor[1])[3] - font.getbbox("x", anchor="ls")[3]
    for i, c in enumerate(text):
        if c in "şŞ":
            s = plain[i]
            left = font.getlength(plain[: i + 1]) - font.getlength(s)
            body = font.getbbox(s, anchor="ls")
            parts.append(((x + left + (body[0] + body[2] - mark[0] - mark[2]) / 2, xy[1] + drop), "¸"))
    for width, colour in ((stroke_width, stroke_fill), (0, fill)):
        if colour is None:
            continue
        for at, piece in parts:
            draw.text(at, piece, font=font, fill=colour, stroke_width=width, stroke_fill=colour,
                      anchor="ls" if piece == "¸" else "l" + anchor[1])


@lru_cache(128)
def _label(text):
    font = _font(240)
    box = font.getbbox(text, stroke_width=22)
    tile = Image.new("RGBA", (box[2] - box[0] + 40, box[3] - box[1] + 80))
    draw_text(ImageDraw.Draw(tile), (20 - box[0], 20 - box[1]), text, font, "white", 22, "#130d1c")
    return np.array(tile.crop(tile.getbbox()))


def caption_groups(words, limit=3):
    """Build short display groups without editing the director's word clock."""
    if limit not in (1, 2, 3):
        raise ValueError("Expected 1 to 3 words")
    groups = []
    n = 0
    for word in words:
        text = word["w"].strip()
        if groups:
            g = groups[-1]
            stop = g["w"].rstrip('”"’»)').endswith((".", "?", "!", "…", ",", ":", ";"))
            if (n < limit and not stop and word["s"] - g["e"] < .24
                    and word["e"] - g["s"] <= 1.16 and len(g["w"])+len(text) < 19):
                g["w"] += " " + text
                g["e"] = word["e"]
                n += 1
                continue
        groups.append(dict(w=text, s=word["s"], e=word["e"], grouped=True))
        n = 1
    return groups


def caption(frame, t, words, height=0.696, size=1.0):
    i = next((i for i in reversed(range(len(words))) if words[i]["s"] <= t + 0.016), -1)
    if i < 0 or t > words[i]["e"] + 0.3:
        return
    word = words[i]["w"].strip('" ')
    if (
        i
        and not words[i].get("grouped")
        and words[i - 1]["w"].lower() in "the a an on in one to of his your he it are you and so is".split()
        and words[i]["s"] - words[i - 1]["s"] < 0.3
    ):
        if len(word) + len(words[i - 1]["w"]) <= 10:
            word = words[i - 1]["w"] + " " + word
    if not word:
        return
    im = _label(word)
    H, W = frame.shape[:2]
    dt = t - words[i]["s"]
    pop = 0.94 + 0.14 * ease(0, 0.044, dt) - 0.08 * ease(0.044, 0.109, dt)
    scale = min(W * 0.000415 * size, W * 0.86 / im.shape[1]) * pop
    w, h = [max(1, round(a * scale)) for a in im.shape[1::-1]]
    data = cv.resize(im, (w, h), interpolation=cv.INTER_AREA if scale < 1 else cv.INTER_CUBIC)
    x = (W - w) // 2
    y = int(height * H) - h // 2
    roi = frame[y : y + h, x : x + w]
    roi[:] = roi + data[:, :, 3:] / 255.0 * (data[:, :, 2::-1].astype(float) - roi)


def render(renderer, voice, frames, dest, cache):
    import subprocess
    from tempfile import TemporaryDirectory
    from time import monotonic

    from ..audio import ffmpeg, mix
    from ..review import decode

    start = monotonic()
    w, h = renderer.w, renderer.h
    cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=cache) as tmp:
        audio = Path(tmp) / "mix.wav"
        mix(renderer.scene, voice, frames, audio)
        output = dest.with_suffix(".partial.mp4")
        cmd = [
            ffmpeg(),
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "bgr24",
            "-s",
            f"{w}x{h}",
            "-r",
            str(renderer.scene.fps),
            "-i",
            "-",
            "-i",
            str(audio),
            "-c:v",
            "libx264",
            "-preset",
            "veryfast" if w < 2160 else "slow",
            "-threads",
            "4",
            "-crf",
            "17" if w == 540 else "14",
            "-vf",
            "scale=out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            str(output),
        ]
        try:
            with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
                for i, f in enumerate(frames):
                    if i % 30 == 0:
                        print(f"{i}/{len(frames)} frames | {monotonic() - start:.1f}s", flush=True)
                    pipe.stdin.write(renderer.draw(f).tobytes())
                pipe.stdin.close()
                if pipe.wait():
                    raise RuntimeError("H.264 encode failed")
            levels = decode(output)
            if levels["peak_dbtp"] > -1:
                raise ValueError("True peak exceeds -1 dBTP")
            output.replace(dest)
            print(f"{dest} | {len(frames)} frames | {monotonic() - start:.1f}s")
        finally:
            output.unlink(missing_ok=True)
