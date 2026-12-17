import math
import unittest
from warli_animation.characters import JOINTS
from warli_animation.interactions import joint_position,grip_position
from warli_animation.exchange import (Exchange, exchange_sample, cup_pose,
    ELDER, BOY, TRANSFER, GIVER_GRIP, RECEIVER_GRIP, CUP_REST, PUT_CUP,
    TOUCH, DROPLETS, BED, spout_at)


class ExchangeTests(unittest.TestCase):
    def test_timing(self):
        self.assertEqual(Exchange().frames,216)
        self.assertEqual(Exchange(30).frames,270)
        self.assertAlmostEqual(ELDER.height/BOY.height,90/70)

    def test_cup_boundary_continuity(self):
        for t,owner in ((TRANSFER.contact,"shared"),(TRANSFER.release,"receiver"),
                        (PUT_CUP,"ground")):
            center,angle,state=cup_pose(t)
            self.assertEqual(state,owner)
            self.assertLess(math.dist(center,cup_pose(t-1e-6)[0]),1e-8)
            self.assertLess(math.dist(center,cup_pose(t+1e-6)[0]),1e-8)
        self.assertEqual(cup_pose(9),(CUP_REST,0.,"ground"))

    def test_all_samples(self):
        prev=None
        for i in range(2161):
            t=i/240
            s=exchange_sample(t)
            for pose,placement,side,grip,states in (
                (s.elder,ELDER,"R",GIVER_GRIP,("giver","shared")),
                (s.boy,BOY,"L",RECEIVER_GRIP,("shared","receiver"))):
                if s.owner in states:
                    self.assertLess(math.dist(placement.world(joint_position(pose,"wrist_"+side)),
                        grip_position(s.cup,s.angle,grip)),1e-9)
                for foot in ("L","R"):
                    target=(JOINTS["hip_"+foot][1][0],.015)
                    self.assertLess(math.dist(joint_position(pose,"ankle_"+foot),target),1e-9)
                    self.assertGreaterEqual(joint_position(pose,"knee_"+foot)[1],.009)
            if s.shoulder_contact:
                self.assertLess(math.dist(ELDER.world(joint_position(s.elder,"wrist_R")),
                    BOY.world(joint_position(s.boy,"shoulder_L"))),1e-9)
            if prev:
                self.assertGreaterEqual(s.wetness,prev.wetness)
                for a,b in ((s.elder,prev.elder),(s.boy,prev.boy)):
                    self.assertTrue(all(abs(val-b.angles[name])<20 for name,val in a.angles.items()))
            prev=s

    def test_shared_grips_and_comfort(self):
        s=exchange_sample(2.5)
        a=ELDER.world(joint_position(s.elder,"wrist_R"))
        b=BOY.world(joint_position(s.boy,"wrist_L"))
        self.assertAlmostEqual(math.dist(a,b),.12)
        self.assertFalse(exchange_sample(TOUCH-.01).shoulder_contact)
        self.assertTrue(exchange_sample(TOUCH).shoulder_contact)

    def test_droplets(self):
        for d in DROPLETS:
            self.assertEqual(cup_pose(d.birth)[2],"receiver")
            self.assertEqual(d.start,spout_at(d.birth))
            self.assertEqual(d.end,BED)
        self.assertEqual(exchange_sample(4.9).wetness,0)
        self.assertEqual(exchange_sample(6.1).wetness,1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Exchange(0)
        for t in (-1,10,float("nan")):
            with self.assertRaises(ValueError):
                exchange_sample(t)
