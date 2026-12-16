import unittest
from warli_animation.locomotion import (RunTransition, run_weight, gait_phase,
    gait_distance, transition_foot, transition_sample)
from warli_animation.characters import JOINTS
from warli_animation.joints import rotate, chain_endpoint


class RunningTests(unittest.TestCase):
    def test_schedule(self):
        self.assertEqual(RunTransition().frames,144)
        self.assertEqual([run_weight(t) for t in (0,1,1.5,2,4,4.5,5,6)],
                         [0,0,.5,1,1,.5,0,0])

    def test_speed(self):
        for t,speed in ((.5,.20),(3,.48),(5.5,.20)):
            self.assertAlmostEqual((gait_distance(t+.001)-gait_distance(t-.001))/.002,speed,places=6)

    def test_targets(self):
        flights=0
        for i in range(144):
            t=i/24
            (x,z),angles=transition_sample(t)
            contacts=[]
            for side in ("L","R"):
                fx,fz,contact=transition_foot(t,side)
                contacts.append(contact)
                lean=angles["waist"]
                hx,hz=rotate(JOINTS["hip_"+side][1],lean)
                actual=chain_endpoint((x+hx,z+.46+hz),
                    [JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1]],
                    [lean+angles["hip_"+side],angles["knee_"+side]])
                self.assertAlmostEqual(actual[0],fx,places=7)
                self.assertAlmostEqual(actual[1],fz,places=7)
                if contact:
                    self.assertAlmostEqual(fz,.015)
            if 2<=t<=4 and not any(contacts):
                flights+=1
        self.assertGreater(flights,0)

    def test_stance_lock(self):
        for side in ("L","R"):
            previous=None
            for i in range(144):
                t=i/24
                x,z,contact=transition_foot(t,side)
                if contact and previous is not None:
                    self.assertAlmostEqual(x,previous,places=7)
                previous=x if contact else None
