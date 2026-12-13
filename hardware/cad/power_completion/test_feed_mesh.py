"""Analytical regression checks for the KiCad local feed resistor mesh.

Run from power_completion with python -m unittest test_feed_mesh.
"""
from math import pi
import unittest

from shapely import box

from check_local_feed import ALPHA, RHO, solve


class FeedMesh(unittest.TestCase):
    # A one-cell wide strip with a via at either end. Each front trace
    # has one square of copper. Each buried layer has five squares.
    bounds = box(0, 0, 2, .25)
    front = box(0, 0, .5, .25).union(box(1.5, 0, 2, .25))
    copper = box(.25, 0, 1.75, .25)
    contacts = [box(0, 0, .25, .25), box(1.75, 0, 2, .25)]
    vias = [(.375, .125), (1.625, .125)]

    def compare(self, depths, sheet, wall, alpha):
        layers = [self.front] + [self.copper]*len(depths)
        result = solve(layers, self.contacts, self.vias, .25, 50, depths, 85, 70,
                       window=self.bounds, trace_rho=sheet, barrel_rho=wall, alpha=alpha)
        # Reduce the two identical via stacks from the deepest layer.
        horizontal = sheet*5/70
        vertical = wall/(pi*.35*50)
        expected = horizontal
        for first, last in reversed(list(zip(depths, depths[1:]))):
            through = expected + 2*(last-first)*vertical
            expected = 1/(1/horizontal + 1/through)
        expected += 2*(depths[0]*vertical + sheet/85)
        self.assertAlmostEqual(result['milliohms_20C'], expected, delta=.0000051)
        self.assertAlmostEqual(result['milliohms_85C'], expected*(1+65*alpha), delta=.0000051)

    def test_single_plane(self):
        self.compare([.9], RHO, RHO, ALPHA)

    def test_three_planes_with_different_barrel_resistivity(self):
        self.compare([.7, .9, 1.1], 18., 20., .0041)

    def test_invalid_layer_order(self):
        with self.assertRaisesRegex(ValueError, 'increasing depth'):
            self.compare([.7, .6], RHO, RHO, ALPHA)

    def test_missing_connection(self):
        with self.assertRaisesRegex(ValueError, 'Missing feed'):
            solve([self.front, self.front], self.contacts, self.vias, .25, 50, .9, 85, 70,
                  window=self.bounds)


if __name__ == '__main__':
    unittest.main()
