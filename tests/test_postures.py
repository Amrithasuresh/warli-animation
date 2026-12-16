import unittest
from warli_animation.postures import Kneel, posture, posture_sample, standing_pose, kneeling_pose
from warli_animation.characters import JOINTS
from warli_animation.joints import rotate, chain_endpoint

class PostureTests(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(Kneel().frames,144)
        self.assertEqual(posture_sample(0),standing_pose())
        self.assertEqual(posture_sample(6),standing_pose())
        self.assertEqual(posture_sample(3),posture_sample(4))
    def test_contacts(self):
        for i in range(145):
            (x,z),a=posture_sample(i/24)
            for side in ('L','R'):
                hx,hz=rotate(JOINTS['hip_'+side][1],a['waist'])
                origin=(x+hx,z+.46+hz)
                offsets=[JOINTS['knee_'+side][1],JOINTS['ankle_'+side][1]]
                angles=[a['waist']+a['hip_'+side],a['knee_'+side]]
                knee=chain_endpoint(origin,offsets[:1],angles[:1])
                foot=chain_endpoint(origin,offsets,angles)
                self.assertGreaterEqual(knee[1],.009-1e-8)
                self.assertAlmostEqual(foot[0],JOINTS['hip_'+side][1][0])
                self.assertAlmostEqual(foot[1],.015)
                self.assertAlmostEqual(sum(angles)+a['ankle_'+side],0)
                if side=='R' and 72<=i<=96:
                    self.assertAlmostEqual(knee[1],.009)
    def test_invalid(self):
        with self.assertRaises(ValueError): posture(2,0)
        with self.assertRaises(ValueError): posture_sample(-1)
        with self.assertRaises(ValueError): Kneel(0)
