import unittest
from warli_animation.actions import StopNotice, stop_distance, stop_foot, stop_sample
from warli_animation.characters import JOINTS
from warli_animation.joints import rotate, chain_endpoint


class StopTests(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(StopNotice().frames,120)
        self.assertAlmostEqual(stop_distance(2.5),.4)
        self.assertEqual(stop_distance(2.5),stop_distance(5))

    def test_speed(self):
        for t,v in ((1,.2),(2,.1),(3,0)):
            self.assertAlmostEqual((stop_distance(t+.001)-stop_distance(t-.001))/.002,v,places=6)

    def test_foot_lock(self):
        for side in ("L","R"):
            for i in range(60,120):
                self.assertAlmostEqual(stop_foot(i/24,side)[0],stop_foot(2.5,side)[0])
                self.assertAlmostEqual(stop_foot(i/24,side)[1],.015)

    def test_all_targets(self):
        for target in (.85,-.05):
            for i in range(120):
                t=i/24
                (x,z),a=stop_sample(t,StopNotice(target_x=target))
                for side in ("L","R"):
                    hx,hz=rotate(JOINTS["hip_"+side][1],a["waist"])
                    actual=chain_endpoint((x+hx,z+.46+hz),
                        [JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1]],
                        [a["waist"]+a["hip_"+side],a["knee_"+side]])
                    for p,q in zip(actual,stop_foot(t,side)):
                        self.assertAlmostEqual(p,q,places=7)

    def test_hold_and_direction(self):
        self.assertEqual(stop_sample(4),stop_sample(5))
        self.assertLess(stop_sample(4)[1]["waist"],0)
        self.assertGreater(stop_sample(4,StopNotice(target_x=-.05))[1]["waist"],0)
