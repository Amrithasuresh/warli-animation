import unittest
from math import pi
from warli_animation.environment import flight_offset


class EnvironmentTests(unittest.TestCase):
    def test_start(self):
        self.assertEqual(flight_offset(0,2,phase=.7),(0,0))

    def test_end(self):
        x,z = flight_offset(1,2,cycles=3)
        self.assertEqual(x,2)
        self.assertAlmostEqual(z,0)

    def test_quarter_cycle(self):
        x,z = flight_offset(.25,4,amplitude=.2,cycles=1)
        self.assertAlmostEqual(x,1)
        self.assertAlmostEqual(z,.2)

    def test_phase(self):
        self.assertAlmostEqual(flight_offset(.5,2,cycles=1,phase=pi/2)[1],-.24)

    def test_invalid(self):
        for t in (-1,2,float("nan")):
            with self.assertRaises(ValueError):
                flight_offset(t,2)
