"""Render matching 9:16 covers directly from a Short's scene and camera."""
import argparse
import json
import runpy
from dataclasses import replace
from pathlib import Path

import cv2 as cv
from .camera import Shot
from .renderer import Renderer
from .export import _label
from .review import grid, save


def title(frame, spec):
    """Use the same caption glyphs and outlines as engine.export."""
    lines = spec.get("title", [])
    if not lines:
        return
    if not isinstance(lines, list) or len(lines) > 2 or any(not s.strip() for s in lines):
        raise ValueError("Provide one or two nonempty lines, or omit the title")
    h, w = frame.shape[:2]
    tiles = [_label(s) for s in lines]
    scale = min(.86*w / max(im.shape[1] for im in tiles),
                spec.get("size", .157)*w/240)
    gap = round(.009*w)
    top = round(h * spec.get("top", .15))
    for im in tiles:
        a = cv.resize(im, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)
        height, width = a.shape[:2]
        if top < 0 or top+height > h:
            raise ValueError("Title outside frame")
        x = (w-width)//2
        target = frame[top:top+height, x:x+width]
        target[:] = target + a[:,:,3:] / 255. * (a[:,:,2::-1].astype(float)-target)
        top += height+gap


def render_set(folder, output, width, variant=None):
    specs = json.loads((folder / "covers.json").read_text(encoding="utf-8"))
    scene = runpy.run_path(str(folder / "scene.py"))["scene"]
    if isinstance(scene, dict):
        scene = scene[variant or next(iter(scene))]
    output.mkdir(exist_ok=True, parents=True)
    r = Renderer(scene, width, ())
    items = []
    try:
        for index, spec in enumerate(specs, 1):
            f = round(spec["at"] * scene.fps)
            if f not in scene.frames():
                raise ValueError(f"Cover {index} time outside the movie")
            shot = scene.shot(f)
            if "camera" in spec:
                camera = spec["camera"]
                # Keep the source shot name, sun, shadow projection and rim.
                shot = replace(shot, start=0, keys=[(0, *camera), (scene.length, *camera)])
                r.scene = replace(scene, shots=[shot])
            else:
                r.scene = scene
            frame = r.draw(f, still=True)
            title(frame, spec)
            save(output / f"Kapak-{index}.png", frame)
            items.append((str(index), cv.resize(frame, (288, 512), interpolation=cv.INTER_AREA)))
        grid(items, output / "Secim.jpg", min(5, len(items)))
    finally:
        r.ctx.release()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("story", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--variant")
    args = ap.parse_args()
    dest = args.out or args.story / "out" / ("cover-tests" if args.draft else "covers")
    render_set(args.story, dest, 540 if args.draft else 1080, args.variant)
