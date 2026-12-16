import unittest
from warli_animation.locomotion import Walk, foot_target, walk_sample, solve_leg
from warli_animation.characters import JOINTS
from warli_animation.joints import chain_endpoint


class WalkTests(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(Walk().frames,144)

    def test_stance(self):
        w = Walk()
        for side,start in (("L",0),("R",.5)):
            self.assertEqual(foot_target(start,side,w),foot_target(start+.5,side,w))

    def test_swing(self):
        w = Walk()
        self.assertAlmostEqual(foot_target(.75,"L",w)[1],.015+w.lift)
        self.assertAlmostEqual(foot_target(1,"L",w)[0]-foot_target(0,"L",w)[0],w.stride)

    def test_all_frames(self):
        w = Walk(stride=.30)
        for i in range(w.frames):
            t = i/w.frames_per_cycle
            (x,z),angles = walk_sample(t,w)
            for side in ("L","R"):
                hx,hz = JOINTS["hip_"+side][1]
                actual = chain_endpoint((x+hx,z+.46+hz),
                    [JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1]],
                    [angles["hip_"+side],angles["knee_"+side]])
                expected = foot_target(t,side,w)
                for a,b in zip(actual,expected):
                    self.assertAlmostEqual(a,b,places=7)
                self.assertAlmostEqual(sum(angles[j+"_"+side] for j in ("hip","knee","ankle")),0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Walk(frames_per_cycle=35)
        with self.assertRaises(ValueError):
            solve_leg((10,0),(0,-1),(0,-1))
