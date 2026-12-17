import math
import unittest
from warli_animation.interactions import (Placement, Pose, Handoff, aim_world,
    grip_position, joint_position, planted_pose)
from warli_animation.characters import JOINTS


class InteractionTests(unittest.TestCase):
    def test_coordinates(self):
        p=Placement((2,-3),1.8)
        local=(.13,.67)
        self.assertLess(math.dist(p.local(p.world(local)),local),1e-10)

    def test_fk(self):
        p=Pose((0,0),{})
        for side,sign in (("L",-1),("R",1)):
            self.assertLess(math.dist(joint_position(p,"wrist_"+side),(.165*sign,.37)),1e-10)
        self.assertLess(math.dist(joint_position(p,"head"),(0,.83)),1e-10)

    def test_world_aim_both_arms(self):
        p=Placement((2,-3),1.8)
        pose=planted_pose((0,-.065),-8)
        for side,sign in (("L",-1),("R",1)):
            sx,sz=joint_position(pose,"shoulder_"+side)
            target=p.world((sx+sign*.15,sz-.15))
            solved=aim_world(pose,p,side,target)
            self.assertLess(math.dist(p.world(joint_position(solved,"wrist_"+side)),target),1e-10)
            self.assertEqual(pose.angles["shoulder_"+side],0)

    def test_grips(self):
        self.assertLess(math.dist(grip_position((1,2),90,(.1,0)),(1,2.1)),1e-10)

    def test_ownership(self):
        h=Handoff(1,2)
        self.assertEqual([h.owner(t) for t in (0,1,1.5,2,3)],
                         ["giver","shared","shared","receiver","receiver"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Placement((0,0),0)
        with self.assertRaises(ValueError):
            Handoff(2,1)
        with self.assertRaises(ValueError):
            joint_position(Pose((0,0),{}),"missing")
        with self.assertRaises(ValueError):
            aim_world(planted_pose((0,-.065),0),Placement((0,0),1),"R",(10,20))
