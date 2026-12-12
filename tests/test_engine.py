import unittest
from alignment_app.engine import Geometry, Readings, calculate, movement_text

class TestEngine(unittest.TestCase):
    def setUp(self):
        self.g = Geometry(39.623, 34.906, 122, 14)
        self.z = Readings(0, 0, 0, 0)
    def test_zero_error(self):
        r = calculate(self.g, self.z, self.z, self.z, self.z)
        self.assertEqual((r.near_vertical, r.far_vertical, r.near_horizontal, r.far_horizontal), (0,0,0,0))
    def test_known_formula(self):
        actual = Readings(0, 0, 0.02, 0)
        r = calculate(self.g, self.z, self.z, actual, self.z)
        self.assertAlmostEqual(r.near_vertical, .01)
        self.assertAlmostEqual(r.far_vertical, .01)
    def test_closure(self):
        self.assertAlmostEqual(Readings(0,.025,.053,.028).closure(), 0)
    def test_invalid_geometry(self):
        with self.assertRaises(ValueError):
            calculate(Geometry(1, 1, 0, 1), self.z, self.z, self.z, self.z)
    def test_label(self):
        self.assertEqual(movement_text(-.01, 'vertical'), 'REMOVE SHIMS')
if __name__ == '__main__': unittest.main()
