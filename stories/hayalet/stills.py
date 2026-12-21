"""python stills.py out.jpg WIDTH COLS name:frac ... | all"""
import os
import sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import cv2
import numpy as np
import scene as S
from engine.renderer import Renderer
out, w, cols, *what = sys.argv[1:]
w, cols = int(w), int(cols)
os.environ["INNER"] = str(int(w * 1.4))
r = Renderer(S.scene, w, [])
names = [s.name for s in S.shots]
if what[0] == "all":
    what = [f"{n}:{u}" for n in names for u in (.15, .85)]
if what[0] == "part":
    k, n = map(int, what[1].split("/"))
    names = names[len(names) * (k - 1) // n: len(names) * k // n]
    what = [f"{q}:{u}" for q in names for u in (.12, .5, .9)]
ims = []
for q in what:
    name, u = q.split(":")
    _, a, b = S.FN[name]
    f = min(round(b * 30) - 1, max(round(a * 30), round((a + float(u) * (b - a)) * 30)))
    im = r.draw(f, still=True)
    cv2.putText(im, f"{name} {f/30:.2f}", (5, 16), 0, .45, (0, 0, 0), 3)
    cv2.putText(im, f"{name} {f/30:.2f}", (5, 16), 0, .45, (255, 255, 255), 1)
    ims.append(im)
while len(ims) % cols:
    ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]), [1, 90])
