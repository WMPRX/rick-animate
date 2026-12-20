import unittest
from copy import deepcopy
import numpy as np
from engine.animation.performance import present, reveal, shovel
from engine.characters.presets import pip
from engine.core import V, Mesh
from engine.export import caption_groups


def mesh():
    m = Mesh()
    m.eye = V(2, 3, 7)
    return m


class PerformanceTests(unittest.TestCase):
    def test_shovel_rig(self):
        for scale in (.75, 1, 1.25):
            soles = []
            for t in np.linspace(0, 2, 17):
                m = mesh()
                hands, socket, B = shovel(m, t, pip, V(2,0,1), .63, period=2, scale=scale)
                soles.append(m.soles)
                for h, d in zip(hands, (1.83, 1.18)):
                    np.testing.assert_allclose(h, socket + d*scale*B[:,1])
                self.assertGreaterEqual(socket[1]-.271*scale*B[1,1], 0)
                self.assertTrue(np.isfinite(m.pack()[0]).all())
            np.testing.assert_allclose(np.diff(soles,axis=0),0,atol=1e-8)

    def test_clue_keeps_two_grips_through_cut(self):
        for t in (0, .4, .9, 1.3):
            hands, center, B = present(mesh(), t, pip, V(1,0,-3), 1.1, scale=.72)
            np.testing.assert_allclose(np.mean(hands,axis=0),center)
            np.testing.assert_allclose(hands[1]-hands[0],.72*.86*B[:,0])

    def test_reaction_delay_and_settling(self):
        def height(t, delay):
            return reveal(mesh(),t,pip,V(0,0,0),delay=delay)[1][1]
        self.assertGreater(height(.5,0),height(.5,.46)+1)
        self.assertLess(height(1.5,0),height(.5,0))
        self.assertAlmostEqual(height(.5,0),height(1,.5))

    def test_groups_keep_turkish_text_and_original_times(self):
        words = [dict(w=w, s=i*.24, e=i*.24+.22)
                 for i,w in enumerate("İşte o an! Çocuk buzun üstünde".split())]
        words[-1].update(s=2,e=2.38)
        old = deepcopy(words)
        groups = caption_groups(words)
        self.assertEqual([g["w"] for g in groups],["İşte o an!", "Çocuk buzun", "üstünde"])
        self.assertEqual(groups[0]["e"],words[2]["e"])
        self.assertEqual(words,old)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            shovel(mesh(),0,pip,V(0,0,0),period=0)
        with self.assertRaises(ValueError):
            present(mesh(),0,pip,V(0,0,0),span=-.1)
        with self.assertRaises(ValueError):
            caption_groups([],4)
