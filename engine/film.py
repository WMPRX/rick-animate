"""Whole-film render on several processes, then the finished file with sound."""
import json
import os
import runpy
import subprocess
import sys
from pathlib import Path
from time import monotonic

COLOUR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def _load(folder):
    from .voice import _validate

    scene = runpy.run_path(str(folder / "scene.py"))["scene"]
    if isinstance(scene, dict):
        raise ValueError("film renders one scene. Use render for a set of variants")
    return scene, _validate(json.loads((folder / "words.json").read_text(encoding="utf-8-sig")))


def _part(job):
    folder, width, frames, dest = job
    os.environ["INNER"] = str(width)
    from .audio import ffmpeg
    from .renderer import Renderer

    scene, words = _load(folder)
    renderer = Renderer(scene, width, words)
    cmd = [ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{width}x{width * 16 // 9}",
           "-r", str(scene.fps), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264",
           "-preset", "medium", "-crf", "16", "-threads", "1", "-pix_fmt", "yuv420p", *COLOUR, str(dest)]
    try:
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            for f in frames:
                pipe.stdin.write(renderer.draw(f, still=True).tobytes())
            pipe.stdin.close()
            if pipe.wait():
                raise RuntimeError("H.264 encode failed")
    finally:
        renderer.ctx.release()
    return dest


def pictures(folder, dest, width=1080, span=None, workers=None):
    """Silent picture track. span=(start, end) in scene seconds. Every worker loads the scene again."""
    from multiprocessing import get_context

    from .audio import ffmpeg

    folder, dest = Path(folder).resolve(), Path(dest)
    if width % 18 or not 180 <= width <= 2160:
        raise ValueError("Use a width divisible by 18 from 180 to 2160")
    scene, _ = _load(folder)                             # also fills any drawing cache once
    last = len(scene.frames())
    a, b = (round(x * scene.fps) for x in span) if span else (0, last)
    if not 0 <= a < b <= last:
        raise ValueError(f"Choose a span inside 0 to {scene.length:g} s")
    workers = workers or min(4, os.cpu_count() or 1)
    n = min(b - a, workers * 3)                          # more parts than workers evens out slow stretches
    edge = [a + (b - a) * i // n for i in range(n + 1)]
    cache = folder / ".cache" / f"film-{os.getpid()}"
    cache.mkdir(parents=True)
    jobs = [(folder, width, range(edge[i], edge[i + 1]), cache / f"{i:03}.mp4") for i in range(n)]
    before = os.environ.get("LP_NUM_THREADS")
    os.environ["LP_NUM_THREADS"] = "1"                   # software OpenGL: one thread each beats many threads on one
    start = monotonic()
    try:
        with get_context("spawn").Pool(workers) as pool:
            for done, _ in enumerate(pool.imap(_part, jobs), 1):
                print(f"{done}/{n} parts | {monotonic() - start:.0f}s", flush=True)
        (cache / "list.txt").write_text("".join(f"file '{j[3].name}'\n" for j in jobs))
        dest.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(cache / "list.txt"),
                        "-c", "copy", str(dest)], check=True)
    finally:
        if before is None:
            os.environ.pop("LP_NUM_THREADS")
        else:
            os.environ["LP_NUM_THREADS"] = before
        for f in cache.iterdir():
            f.unlink()
        cache.rmdir()
    return dest


def sound(folder):
    """The story's own sound.py if there is one, otherwise the cue mixer. Returns out/mix.wav."""
    folder = Path(folder).resolve()
    out = folder / "out/mix.wav"
    out.parent.mkdir(exist_ok=True)
    if (folder / "sound.py").exists():
        root = str(Path(__file__).resolve().parents[1])  # stories may live outside the checkout
        path = os.pathsep.join(filter(None, (root, os.environ.get("PYTHONPATH"))))
        subprocess.run([sys.executable, str(folder / "sound.py")], check=True, env=os.environ | {"PYTHONPATH": path})
        if not out.exists():
            raise ValueError("sound.py must write out/mix.wav")
    else:
        from .audio import mix

        scene, _ = _load(folder)
        mix(scene, folder / "voice.mp3", scene.frames(), out)
    return out


def film(folder, width=1080, name="film", workers=None):
    """Render pictures and sound, join them and check the finished file."""
    from .audio import ffmpeg
    from .review import decode

    folder = Path(folder).resolve()
    scene, _ = _load(folder)
    wav = sound(folder)
    silent = pictures(folder, folder / f"out/{name}-silent.mp4", width, workers=workers)
    dest = folder / f"out/{name}.mp4"
    part = dest.with_suffix(".partial.mp4")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(silent), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
                    *COLOUR, "-c:a", "aac", "-b:a", "256k", "-t", f"{scene.length:g}", "-movflags", "+faststart", str(part)], check=True)
    if decode(part)["peak_dbtp"] > -1:
        part.unlink()
        raise ValueError("True peak exceeds -1 dBTP")
    part.replace(dest)
    silent.unlink()
    print(dest)
    return dest
