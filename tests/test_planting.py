import math
import unittest
from warli_animation.characters import JOINTS
from warli_animation.joints import chain_endpoint, rotate
from warli_animation.manipulation import pickup_sample, shoulder_position
from warli_animation.planting import (Plant, plant_sample, pot_pose, spout_at,
    STAGING, BED, POT_REST, SPOUT, SET_SEED, TAKE_SEED, PLANT_SEED, COVERED,
    TAKE_POT, PUT_POT, DROPLETS)


class PlantTests(unittest.TestCase):
    def test_timing_and_start_pose(self):
        self.assertEqual(Plant().frames,192)
        self.assertEqual(Plant(fps=30).frames,240)
        root,angles,seed,_ = pickup_sample(6)
        s = plant_sample(0)
        self.assertEqual(s.root,root)
        self.assertEqual(s.seed,seed)
        for name,angle in angles.items():
            self.assertAlmostEqual(s.angles[name],angle)

    def test_seed_transfers(self):
        for t,state,position in ((SET_SEED,"staged",STAGING),
                                 (TAKE_SEED,"held",STAGING),
                                 (PLANT_SEED,"planted",BED),
                                 (COVERED,"covered",BED)):
            s = plant_sample(t)
            self.assertEqual(s.seed_state,state)
            self.assertLess(math.dist(s.seed,position),1e-10)
            self.assertLess(math.dist(s.seed,plant_sample(t-1e-6).seed),1e-8)
        self.assertEqual(plant_sample(2).seed,STAGING)
        self.assertEqual(plant_sample(8).seed,BED)

    def test_pot_transfers(self):
        for t,state in ((TAKE_POT,"held"),(PUT_POT,"ground")):
            s = plant_sample(t)
            self.assertEqual(s.pot_state,state)
            self.assertLess(math.dist(s.pot,POT_REST),1e-10)
            self.assertLess(math.dist(s.pot,plant_sample(t-1e-6).pot),1e-8)
            self.assertAlmostEqual(s.pot_angle,0)
        self.assertAlmostEqual(pot_pose(6)[1],65)
        self.assertEqual(pot_pose(8),(POT_REST,0.,"ground"))

    def test_all_samples(self):
        previous = None
        for i in range(8*240+1):
            t = i/240
            s = plant_sample(t)
            lean = s.angles["waist"]
            wrist = chain_endpoint(shoulder_position(s.root,lean),
                [JOINTS["elbow_R"][1],JOINTS["wrist_R"][1]],
                [lean+s.angles["shoulder_R"],s.angles["elbow_R"]])
            self.assertLess(math.dist(wrist,s.wrist),1e-9)
            if s.seed_state == "held":
                self.assertEqual(s.seed,s.wrist)
            if s.pot_state == "held":
                self.assertEqual(s.pot,s.wrist)
            self.assertFalse(s.seed_state == "held" and s.pot_state == "held")
            for side in ("L","R"):
                hx,hz = rotate(JOINTS["hip_"+side][1],lean)
                ankle = chain_endpoint((s.root[0]+hx,s.root[1]+.46+hz),
                    [JOINTS["knee_"+side][1],JOINTS["ankle_"+side][1]],
                    [lean+s.angles["hip_"+side],s.angles["knee_"+side]])
                self.assertLess(math.dist(ankle,(JOINTS["hip_"+side][1][0],.015)),1e-9)
            if previous:
                self.assertTrue(all(abs(angle - previous.angles[name]) < 15
                                    for name,angle in s.angles.items()))
                self.assertGreaterEqual(s.hole,previous.hole)
                self.assertGreaterEqual(s.cover,previous.cover)
                self.assertGreaterEqual(s.wetness,previous.wetness)
            previous = s

    def test_spout_and_wetting(self):
        for d in DROPLETS:
            s = plant_sample(d.birth)
            self.assertEqual(s.pot_state,"held")
            delta = rotate(SPOUT,s.pot_angle)
            self.assertLess(math.dist(d.start,tuple(x+y for x,y in zip(s.pot,delta))),1e-10)
            self.assertEqual(d.start,spout_at(d.birth))
            self.assertGreater(d.start[1],d.end[1])
            self.assertAlmostEqual(d.end[0],BED[0])
        self.assertEqual(plant_sample(5.6).wetness,0)
        self.assertEqual(plant_sample(6.8).wetness,1)
        self.assertEqual(plant_sample(8).cover,1)

    def test_invalid(self):
        for t in (-1,9,float("nan")):
            with self.assertRaises(ValueError):
                plant_sample(t)
        with self.assertRaises(ValueError):
            Plant(0)
