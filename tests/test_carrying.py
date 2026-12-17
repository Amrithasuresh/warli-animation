import math
import unittest

from warli_animation.carrying import (Carry, START, STOP, STEPS, STEP_TIME,
    carry_distance, carry_foot, carry_sample)
from warli_animation.characters import JOINTS
from warli_animation.joints import chain_endpoint
from warli_animation.manipulation import pickup_sample, shoulder_position


class CarryTests(unittest.TestCase):
    def test_duration_and_distance(self):
        config = Carry()
        self.assertEqual(config.frames, 144)
        self.assertEqual(Carry(fps=30).frames, 180)
        self.assertEqual(carry_distance(START, config), 0)
        self.assertAlmostEqual(carry_distance(STOP, config), 5 * config.step_length)
        self.assertEqual(carry_distance(STOP, config), carry_distance(6, config))

    def test_speed_and_continuity(self):
        dt = 1e-5
        for t in (START, STOP):
            speed = (carry_distance(t + dt) - carry_distance(t - dt)) / (2 * dt)
            self.assertLess(abs(speed), dt)
        for t in (START + STEP_TIME, STOP - STEP_TIME):
            left = (carry_distance(t) - carry_distance(t - dt)) / dt
            right = (carry_distance(t + dt) - carry_distance(t)) / dt
            self.assertAlmostEqual(left, right, places=5)
        xs = [carry_distance(i / 240) for i in range(1441)]
        self.assertTrue(all(a <= b for a, b in zip(xs, xs[1:])))

    def test_contacts_and_step_count(self):
        config = Carry()
        for i in range(STEPS):
            start = START + i * STEP_TIME
            moving = "R" if i % 2 == 0 else "L"
            planted = "L" if moving == "R" else "R"
            anchors = [carry_foot(start + j * STEP_TIME / 24, planted, config)
                       for j in range(25)]
            for x, z, contact in anchors:
                self.assertAlmostEqual(x, anchors[0][0])
                self.assertAlmostEqual(z, .015)
                self.assertTrue(contact)
            _, z, contact = carry_foot(start + STEP_TIME / 2, moving, config)
            self.assertAlmostEqual(z, .015 + config.lift)
            self.assertFalse(contact)

    def test_pose_and_prop_continuity_from_pickup(self):
        root, angles, seed, state = pickup_sample(6)
        carry_root, carry_angles, carry_seed, carry_state = carry_sample(0)
        self.assertEqual((root, seed, state), (carry_root, carry_seed, carry_state))
        for name, angle in angles.items():
            self.assertAlmostEqual(angle, carry_angles[name])
        last = carry_sample(6)
        for name, angle in carry_angles.items():
            self.assertAlmostEqual(angle, last[1][name])
        self.assertAlmostEqual(last[2][0] - seed[0], carry_distance(6))
        self.assertAlmostEqual(last[2][1], seed[1])

    def test_all_frames_and_parameter_limits(self):
        for config in (Carry(), Carry(step_length=.1, lift=.03),
                       Carry(step_length=.2, lift=.05), Carry(fps=30)):
            for i in range(config.frames + 1):
                t = i / config.fps
                root, angles, seed, state = carry_sample(t, config)
                self.assertEqual(state, "held")
                wrist = chain_endpoint(shoulder_position(root, 0),
                        [JOINTS["elbow_R"][1], JOINTS["wrist_R"][1]],
                        [angles["shoulder_R"], angles["elbow_R"]])
                self.assertLess(math.dist(wrist, seed), 1e-9)
                for side in ("L", "R"):
                    hx, hz = JOINTS["hip_" + side][1]
                    ankle = chain_endpoint((root[0]+hx, root[1]+.46+hz),
                        [JOINTS["knee_"+side][1], JOINTS["ankle_"+side][1]],
                        [angles["hip_"+side], angles["knee_"+side]])
                    self.assertLess(math.dist(ankle, carry_foot(t, side, config)[:2]), 1e-9)

    def test_arm_layer(self):
        a = carry_sample(START + .5 * STEP_TIME)[1]
        b = carry_sample(START + 1.5 * STEP_TIME)[1]
        self.assertGreater(a["shoulder_L"], 0)
        self.assertLess(b["shoulder_L"], 0)
        self.assertLess(abs(a["shoulder_R"] - b["shoulder_R"]), 10)

    def test_invalid(self):
        for kwargs in ({"fps": 0}, {"fps": True}, {"step_length": .5}, {"lift": 0}):
            with self.assertRaises(ValueError):
                Carry(**kwargs)
        for t in (-1, 7, float("nan")):
            with self.assertRaises(ValueError):
                carry_sample(t)
        with self.assertRaises(ValueError):
            carry_foot(0, "X")
