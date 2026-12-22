import unittest
from math import pi

import numpy as np

from engine.animation import glance, motion
from engine.camera import Shot
from engine.characters.presets import dew, pip, ren, guest
from engine.checks import _contacts
from engine.core import Mesh, V
from engine.scene import Scene


def mesh():
    m = Mesh()
    m.eye = V(2, 3, 7)
    return m


class MotionTests(unittest.TestCase):
    def test_waiting_head_is_still(self):
        for spec in (dew, pip, ren, guest):
            heads = [motion.stand(mesh(), t, spec, V(1, 0, 2), yaw=.3) for t in np.arange(0, 4, .1)]
            for h, H in heads[1:]:
                np.testing.assert_allclose(h, heads[0][0], atol=1e-9)
                np.testing.assert_allclose(H, heads[0][1], atol=1e-9)

    def test_walking_head_stays_level(self):
        for t in np.arange(0, 2, .05):
            _, H = motion.walk(mesh(), t, ren, V(0, 0, 0), yaw=.2)
            self.assertAlmostEqual(H[1, 0], 0, places=9)

    def test_glance_rests_between_looks(self):
        v = np.array([glance(t, 1) for t in np.arange(0, 11, 1 / 30)])
        self.assertGreater((abs(np.diff(v)) < 1e-9).mean(), .7)
        self.assertLessEqual(abs(v).max(), 1)

    def test_sized_walk_and_run_plant(self):
        sh = Shot("gait", 0, [(0, (3,2,6), (0,1,0), 56), (1, (2,2,7), (0,1,1), 56)])
        for gait in (motion.walk, motion.run):
            def animate(m, t):
                gait(m, t, ren, V(-.5,0,0), yaw=.2, scale=.72)
            scene = Scene(1, [sh], lambda m: None, animate)
            rows = _contacts(scene, sh, scene.frames())
            self.assertTrue(any(r["held"] for r in rows))
            self.assertLess(max(max(r["heel_px"],r["toe_px"]) for r in rows), 2)

    def test_scaled_grip_is_the_rope_endpoint(self):
        point = V(2, .25, 1.4)
        for scale in (.735, 1, 1.18):
            m = mesh()
            hands, *_ = motion.prone(m, .4, pip, V(2,0,0), sc=scale, grip=point)
            np.testing.assert_allclose(hands[1], point)
            hands, *_ = motion.pull(m, .5, dew, V(2,0,3), V(2,0,1), point, .6, scale)
            np.testing.assert_allclose(hands[1], point)
            motion.rope(m, point, V(.5,.2,2))
            ends = m.v[-1].reshape(30,10,-1)[0, :-1, :3]
            np.testing.assert_allclose(ends.mean(axis=0), point, atol=1e-6)

    def test_submersion_releases_foot_contacts(self):
        m=mesh()
        motion.stand(m,0,ren,V(2,0,0))
        before=len(m.contacts)
        high,_=motion.swim(m,0,pip,0,0,0)
        low,_=motion.swim(m,.57,pip,0,0,.57)
        self.assertGreater(high[1]-low[1],2)
        self.assertEqual(len(m.contacts),before)

    def test_crawl_reach_and_roll(self):
        p=V(0,0,0)
        _,high,_=motion.crawl(mesh(),0,pip,p,lower=1)
        hands,low,_=motion.crawl(mesh(),1,pip,p,lower=1,wide=1)
        self.assertGreater(high[1]-low[1],1.5)
        self.assertGreater(hands[1][0]-hands[0][0],2)
        _,advanced,_=motion.crawl(mesh(),3,pip,p,lower=1)
        self.assertGreater(advanced[2],low[2]+.5)
        roll=lambda t: motion.roll_sideways(mesh(),t,pip,p,pi/2,duration=2,turns=1)
        _,a,A=roll(0)
        _,b,B=roll(2)
        np.testing.assert_allclose((b-a)[[0,2]],[0,-3.36],atol=1e-6)
        self.assertLess(A[:,1]@roll(1)[2][:,1],-.9)
        self.assertGreater(A[:,1]@B[:,1],.9)

    def test_repeatable_scrubbing_and_different_costumes(self):
        for spec in (pip, dew, ren, guest):
            def draw(t):
                m=mesh()
                motion.crawl(m,t,spec,V(0,0,0))
                motion.react(m,t,spec,V(2,0,0),both=True,angry=True)
                return m.pack()[0]
            expected = draw(1.3)
            draw(2)
            self.assertTrue(np.isfinite(expected).all())
            np.testing.assert_array_equal(expected,draw(1.3))

    def test_invalid_duration_and_scale(self):
        with self.assertRaises(ValueError):
            motion.roll_sideways(mesh(),0,pip,V(0,0,0),duration=0)
        with self.assertRaises(ValueError):
            motion.prone(mesh(),0,pip,V(0,0,0),sc=0)
