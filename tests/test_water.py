import unittest
from warli_animation.water import Droplet, emit_droplets, wet_fraction


class WaterTests(unittest.TestCase):
    def test_lifetime(self):
        d = Droplet(1,.5,(0,1),(1,0))
        self.assertIsNone(d.position(.99))
        self.assertEqual(d.position(1),(0,1))
        self.assertEqual(d.position(1.25),(.5,.75))
        self.assertIsNone(d.position(1.5))

    def test_emission(self):
        drops = emit_droplets(lambda t:(t,1),(0,0),
                              start=1,count=3,interval=.25,fall_time=.5)
        self.assertEqual([d.start[0] for d in drops],[1,1.25,1.5])
        self.assertEqual(wet_fraction(1.49,drops),0)
        self.assertAlmostEqual(wet_fraction(1.5,drops),1/3)
        self.assertEqual(wet_fraction(2,drops),1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Droplet(0,1,(0,0),(0,1))
        with self.assertRaises(ValueError):
            Droplet(0,0,(0,1),(0,0))
        with self.assertRaises(ValueError):
            emit_droplets(lambda t:(0,1),(0,0),start=0,count=0,interval=.1,fall_time=.2)
        with self.assertRaises(ValueError):
            wet_fraction(0,())
