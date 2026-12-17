import unittest
from warli_animation.manipulation import Pickup, SEED, pickup_sample, shoulder_position
from warli_animation.characters import JOINTS
from warli_animation.joints import chain_endpoint, rotate

class PickupTests(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(Pickup().frames,144)
        self.assertEqual(pickup_sample(0)[3],"ground")
        self.assertEqual(pickup_sample(3)[3],"held")
        self.assertEqual(pickup_sample(3)[2],SEED)
    def test_contacts(self):
        for i in range(145):
            t=i/24
            root,a,seed,state=pickup_sample(t)
            lean=a["waist"]
            wrist=chain_endpoint(shoulder_position(root,lean),
                [JOINTS["elbow_R"][1],JOINTS["wrist_R"][1]],
                [lean+a["shoulder_R"],a["elbow_R"]])
            if state=="held":
                for p,q in zip(wrist,seed): self.assertAlmostEqual(p,q)
            else: self.assertEqual(seed,SEED)
            for side in ("L","R"):
                hx,hz=rotate(JOINTS["hip_"+side][1],lean)
                ankle=chain_endpoint((root[0]+hx,root[1]+.46+hz),
                    [JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1]],
                    [lean+a["hip_"+side],a["knee_"+side]])
                self.assertAlmostEqual(ankle[0],JOINTS["hip_"+side][1][0])
                self.assertAlmostEqual(ankle[1],.015)
    def test_invalid(self):
        with self.assertRaises(ValueError): pickup_sample(-1)
        with self.assertRaises(ValueError): Pickup(0)
