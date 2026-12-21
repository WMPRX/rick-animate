"""Parallel render: python stories/kolera/film.py NAME [WIDTH] [T0 T1]. Pictures only, frames go straight to x264."""
import json, os, runpy, subprocess, sys
from multiprocessing import Pool
from pathlib import Path

P = Path(__file__).resolve().parent
ROOT = P.parents[1]
os.environ["LP_NUM_THREADS"] = "1"
sys.path[:0] = [str(ROOT), str(P)]
N = 4


def part(a):
    name, w, k, frames = a
    os.environ["INNER"] = str(w)
    from engine.renderer import Renderer
    s = runpy.run_path(str(P / "scene.py"))["scene"]
    r = Renderer(s, w, json.loads((P / "words.json").read_text()))
    f = P / f".cache/{name}{k}.mp4"
    h = w * 16 // 9
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-threads", "1", "-pix_fmt", "yuv420p",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(f)], stdin=subprocess.PIPE)
    for i in frames:
        q.stdin.write(r.draw(i, still=True).tobytes())
    q.stdin.close()
    assert q.wait() == 0
    return f


if __name__ == "__main__":
    name = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
    a, b = (round(float(x) * 30) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0, round(94.6 * 30))
    n = 3 * N; e = [a + (b - a) * i // n for i in range(n + 1)]
    runpy.run_path(str(P / "scene.py"))                    # fills the atlas cache once
    with Pool(N) as p:
        fs = p.map(part, [(name, w, k, range(e[k], e[k + 1])) for k in range(n)], 1)
    lst = P / f".cache/{name}.txt"; lst.write_text("".join(f"file '{f}'\n" for f in fs))
    out = P / f"out/{name}.mp4"; out.parent.mkdir(exist_ok=True)
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)])
    for f in fs:
        f.unlink()
    print(out)
