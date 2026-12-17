import math
import unittest
from warli_animation.geometry import circle, triangle, line


class GeometryTests(unittest.TestCase):
    def test_circle_radius(self):
        points = circle((2,3), 4, 32)
        self.assertEqual(len(points),32)
        for x,z in points:
            self.assertAlmostEqual(math.hypot(x-2,z-3),4)

    def test_circle_invalid(self):
        for radius in (0,-1,float("nan")):
            with self.assertRaises(ValueError):
                circle((0,0),radius)
        with self.assertRaises(ValueError):
            circle((0,0),1,2)

    def test_triangle(self):
        self.assertEqual(triangle((0,0),(1,0),(0,1)),[(0,0),(1,0),(0,1)])
        with self.assertRaises(ValueError):
            triangle((0,0),(1,1),(2,2))

    def test_line_width(self):
        p=line((0,0),(3,4),.2)
        self.assertAlmostEqual(math.dist(p[0],p[1]),.2)
        self.assertAlmostEqual(math.dist(p[1],p[2]),5)

    def test_line_invalid(self):
        with self.assertRaises(ValueError):
            line((0,0),(0,0),1)
        with self.assertRaises(ValueError):
            line((0,0),(1,0),0)


if __name__ == "__main__":
    unittest.main()
