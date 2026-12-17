"""Pure Python camera timing tests."""
import unittest
from warli_animation.cameras import frame_count, linear_position


class CameraTests(unittest.TestCase):
    def test_duration(self):
        self.assertEqual(frame_count(6), 144)
        self.assertEqual(frame_count(0.5), 12)

    def test_invalid_duration(self):
        for seconds in (0, -1, float("nan"), 0.01):
            with self.assertRaises(ValueError):
                frame_count(seconds)
        with self.assertRaises(ValueError):
            frame_count(6, 0)

    def test_endpoints(self):
        self.assertEqual(linear_position(-2, 2, 1, 1, 144), -2)
        self.assertEqual(linear_position(-2, 2, 144, 1, 144), 2)

    def test_midpoint(self):
        self.assertAlmostEqual(linear_position(-2, 2, 2, 1, 3), 0)

    def test_invalid_range(self):
        with self.assertRaises(ValueError):
            linear_position(0, 1, 1, 1, 1)
        with self.assertRaises(ValueError):
            linear_position(0, 1, 0, 1, 144)
