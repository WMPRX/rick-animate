import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from engine import transitions
from engine.checks.sway import follow, swaying
from engine.camera import Shot, dive, emerge, metrics, project
from engine.core import Mesh, V
from engine.scene import Scene
from engine.toon import TONES, XRAY, Atlas, barrel, counter, shader, who, xray
from engine.transitions import Transition

KEYS = [(0, (0, 1, 6), (0, 1, 0), 50), (2, (0, 1, 5), (0, 1, 0), 50)]


def scene(**k):
    return Scene(2, [Shot("a", 0, KEYS), Shot("b", 1, KEYS)], lambda m: None, lambda m, t: None, **k)


class Transitions(unittest.TestCase):
    def play(self, tr):
        s = scene(transitions=(tr,))
        flat = lambda v: np.full((96, 54, 3), v, np.uint8)
        look = dict(a=40, b=200)
        return [transitions.apply(s, f, flat(look[s.shot(f).name]), lambda shot: flat(look[shot.name])) for f in s.frames()]

    def test_dissolve_is_steady_across_the_cut(self):
        level = np.array([f.mean() for f in self.play(Transition("dissolve", 1))])
        self.assertEqual((level[25], level[35]), (40, 200))
        step = np.diff(level)
        self.assertGreaterEqual(step.min(), 0)
        self.assertLess(step.max(), 40)                 # no jump of 160 anywhere
        self.assertEqual(int((step > 0).sum()), 8)

    def test_burst_swaps_colours_and_ends(self):
        frames = self.play(Transition("burst", .5, paper="#ffffff", ink="#000000"))
        self.assertTrue((frames[14] == 40).all() and (frames[17] == 40).all())
        np.testing.assert_allclose(frames[15].astype(int) + frames[16], 255, atol=3)

    def test_stencil_has_two_colours(self):
        s = scene(transitions=(Transition("stencil", 0),))
        ramp = np.repeat(np.repeat(np.linspace(0, 255, 96)[:, None, None], 54, 1), 3, 2).astype(np.uint8)
        out = transitions.apply(s, 0, ramp, None)
        self.assertGreater(np.isin(out[:, 0, 0], (107, 234)).mean(), .85)

    def test_rejects_mistakes(self):
        for bad in (dict(kind="wipe", at=1), dict(kind="burst", at=-1), dict(kind="burst", at=1, ink="red"), dict(kind="flash", at=1, frames=99)):
            with self.subTest(bad), self.assertRaises(ValueError):
                Transition(**bad)
        with self.assertRaises(ValueError):
            scene(transitions=(Transition("dissolve", .5),))
        with self.assertRaises(ValueError):
            scene(transitions=(Transition("burst", 2.5),))


class Camera(unittest.TestCase):
    def test_dive_and_emerge_meet_at_the_surface(self):
        p, n = V(0, 2, .4), (0, 0, 1)
        a = Shot("a", 0, dive([(0, (1, 2, 6), (0, 2, 0), 50), (2, (1, 2, 6), (0, 2, 0), 50)], 2, p, n), sd=.06)
        b = Shot("b", 2, emerge([(2, (1, 2, 6), (0, 2, 0), 50), (4, (1, 2, 6), (0, 2, 0), 50)], 2, p, n), sd=.06)
        for shot in (a, b):
            eye = project(shot.spline(2.))[0]
            self.assertLess(np.linalg.norm(eye - p), .22)
            f = np.arange(round(shot.start * 30), round(shot.start * 30) + 60) / 30
            self.assertLess(metrics(shot, f)["isolated_jerk_pct"], 5)
            self.assertGreater(eye[2] - p[2], .10)       # never crosses the cloth
        self.assertGreater(np.linalg.norm(a.spline(.5)[:3] - p), 4)
        with self.assertRaises(ValueError):
            dive([(1.95, (1, 2, 6), (0, 2, 0), 50)], 2, p, n)

    def test_caption_height_belongs_to_the_shot(self):
        self.assertEqual(Shot("a", 0, KEYS).caption, .696)
        with self.assertRaises(ValueError):
            Shot("a", 0, KEYS, caption=1.2)


class Toon(unittest.TestCase):
    def test_xray_only_changes_what_is_inside(self):
        m = Mesh()
        barrel(m, V(0, 0, 0))
        before = len(m.v)
        with xray(m):
            barrel(m, V(2, 0, 0))
            m.box(V(4, 0, 0), (1, 1, 1), 80)
        kinds = np.concatenate([v[:, 9] for v in m.v[:before]]), np.concatenate([v[:, 9] for v in m.v[before:]])
        self.assertFalse(np.isin(kinds[0], (XRAY, XRAY + 1)).any())
        self.assertTrue(np.isin(kinds[1], (XRAY, XRAY + 1)).all())

    def test_atlas_and_counter(self):
        a = Atlas(1024)
        a.plate("s", "ŞİŞLİ", w=512, h=128)
        a.digits()
        boxes = list(a.rect.values())
        for i, (x, y, w, h) in enumerate(boxes):
            for X, Y, W, H in boxes[i + 1 :]:
                self.assertTrue(x + w <= X or X + W <= x or y + h <= Y or Y + H <= y)
        for value in (0, 9.3, 19.8, 99):
            m = Mesh()
            counter(m, V(0, 0, 0), a, value)
            self.assertTrue(np.isfinite(m.pack()[0]).all())
        with self.assertRaises(ValueError):
            counter(Mesh(), V(0, 0, 0), a, 100)
        with self.assertRaises(ValueError):
            for i in range(50):
                a.plate(str(i), "DOLU")

    def test_shader_and_cast(self):
        self.assertEqual(len(TONES), 28)
        self.assertIn("if(k==120)", shader("if(k==120)c=vec3(1.);"))
        with self.assertRaises(ValueError):
            who("X", "coat", *["#ffffff"] * 5, hat="crown")


    def test_gaze_keeps_the_person(self):
        from dataclasses import replace

        from engine.characters import _material, _palette

        hero = who("Jo", "coat", *["#808080"] * 5).spec
        m = Mesh()
        _material(m, replace(hero, gaze=(1, 0)), "panic")
        self.assertEqual(_palette(m, (hero,))[0, 0, 2], 1)


class Stillness(unittest.TestCase):
    """A standing person's head must not drift by itself. That was the look of every early film."""

    def heads(self, draw, seconds=4):
        tracks = {}
        for f in range(seconds * 30):
            m = Mesh()
            m.eye = V(0, 2, 6)
            draw(m, f / 30)
            follow(tracks, f, m.heads)
        return next(iter(tracks.values()))

    def test_standing_heads_hold_still(self):
        from engine.animation import motion
        from engine.characters.presets import dew, pip
        from engine.toon import act

        people = [lambda m, t, w=who("Jo", style, *["#808080"] * 5, hat="top"): act(m, t, w, V(0, 0, 0), .3) for style in ("coat", "gown", "apron")]
        people += [lambda m, t, s=s: motion.stand(m, t, s, V(0, 0, 0), .3) for s in (dew, pip)]
        for draw in people:
            track = self.heads(draw)
            self.assertEqual(np.ptp([r[1] for r in track], axis=0).max(), 0)
            self.assertEqual(np.ptp([r[2] for r in track], axis=0).max(), 0)

    def test_check_tells_sway_from_acting(self):
        from engine.animation import glance
        from engine.toon import act, stride

        jo = who("Jo", "coat", *["#808080"] * 5)
        put = lambda **k: self.heads(lambda m, t: act(m, t, jo, V(0, 0, 0), **{n: f(t) for n, f in k.items()}))
        self.assertTrue(swaying(put(bank=lambda t: .025 * np.sin(1.9 * t)), 30))
        self.assertTrue(swaying(put(turn=lambda t: .12 * np.sin(2.5 * t)), 30))
        self.assertFalse(swaying(put(turn=lambda t: glance(t, .3, 1.)), 30))
        self.assertFalse(swaying(put(nod=lambda t: .1 * np.sin(9.5 * t)), 30))
        self.assertFalse(swaying(self.heads(lambda m, t: stride(m, t, jo, V(0, 0, 0))), 30))

    def test_glance_rests(self):
        from engine.animation import glance

        x = np.array([glance(f / 30, .3, 1., 2) for f in range(300)])
        self.assertLessEqual(abs(x).max(), .3)
        self.assertGreater(np.ptp(x), .1)
        self.assertGreater((np.abs(np.diff(x)) < 1e-12).mean(), .7)
        self.assertLess(np.abs(np.diff(x)).max(), .2)


class Sound(unittest.TestCase):
    def test_studio_repeats_and_masters(self):
        from engine.audio import _meter
        from engine.audio.studio import studio

        with TemporaryDirectory() as tmp:
            voice, got = Path(tmp) / "voice.wav", []
            from scipy.io.wavfile import write
            write(voice, 48000, np.zeros(48000, np.int16))
            for i in range(2):
                s = studio(3, seed=4)
                s.section(0, 3, ("Dm", "A7"), 4, "sneak")
                s.boom(1, .2)
                s.mixdown(voice, Path(tmp) / f"{i}.wav")
                got.append((Path(tmp) / f"{i}.wav").read_bytes())
            self.assertEqual(got[0], got[1])
            lufs, peak = _meter(["-i", str(Path(tmp) / "0.wav")])
            self.assertAlmostEqual(lufs, -14, delta=1.2)
            self.assertLessEqual(peak, -1)


class Rhythm(unittest.TestCase):
    def test_counts_hard_cuts(self):
        import cv2 as cv

        from engine.review import rhythm

        rng = np.random.default_rng(1)
        looks = [cv.resize(rng.integers(0, 255, (16, 9, 3), np.uint8), (216, 384), interpolation=cv.INTER_CUBIC) for _ in range(3)]
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "a.avi"
            out = cv.VideoWriter(str(path), cv.VideoWriter_fourcc(*"MJPG"), 30, (216, 384))
            for f in range(90):
                out.write(np.roll(looks[f // 30], f % 30 // 6, 1))
            out.release()
            result = rhythm.rhythm(path)
            self.assertEqual(result["cut_times"], [1.0, 2.0])
            self.assertIsNone(result["lufs"])
            self.assertEqual(json.loads((Path(tmp) / "a-rhythm.json").read_text())["hard_cuts"], 2)


class Film(unittest.TestCase):
    def test_rejects_bad_spans_before_rendering(self):
        from engine import film

        with patch.object(film, "_load", return_value=(scene(), [])), TemporaryDirectory() as tmp:
            for k in (dict(width=1000), dict(span=(1, 1)), dict(span=(0, 9))):
                with self.subTest(k), self.assertRaises(ValueError):
                    film.pictures(Path(tmp), Path(tmp) / "a.mp4", **k)


if __name__ == "__main__":
    unittest.main()
