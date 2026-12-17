import unittest
from warli_animation.joints import rotate, chain_endpoint


class JointTests(unittest.TestCase):
    def test_rotation(self):
        x,z = rotate((1,0),90)
        self.assertAlmostEqual(x,0)
        self.assertAlmostEqual(z,1)

    def test_rest_chain(self):
        self.assertEqual(chain_endpoint((0,0),[(0,-1),(0,-1)],[0,0]),(0,-2))

    def test_parent_rotation(self):
        x,z = chain_endpoint((0,0),[(0,-1),(0,-1)],[90,0])
        self.assertAlmostEqual(x,2)
        self.assertAlmostEqual(z,0)

    def test_child_rotation(self):
        x,z = chain_endpoint((0,0),[(0,-1),(0,-1)],[0,90])
        self.assertAlmostEqual(x,1)
        self.assertAlmostEqual(z,-1)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            chain_endpoint((0,0),[(1,0)],[])
        with self.assertRaises(ValueError):
            rotate((1,0),float("nan"))
