"""Geometric controls for the copper boundary detector. Requires Shapely 2.1+."""
import unittest
from math import tan, radians

import shapely as sh

from copper import pockets


class LocalCopper(unittest.TestCase):
    def test_convex_corner(self):
        triangle = sh.Polygon([(0,0),(2,1),(1,2)])
        self.assertEqual(pockets(triangle,(0,0)),[])

    def test_angular_notch(self):
        for angle in [15,45,75,89,90,110]:
            y = 3*tan(radians(angle/2))
            gap = sh.Polygon([(0,0),(3,y),(3,-y)])
            shape = sh.box(-2,-2,2,2).difference(gap)
            for copper in [shape,sh.reverse(shape)]:
                hits = pockets(copper,(0,0))
                self.assertEqual([p['degrees'] for p in hits],[angle] if angle<90 else [])
                self.assertEqual(pockets(copper,(-1,0)),[])

    def test_enclosed_and_filled_gap(self):
        gap = sh.Polygon([(0,0),(1,0),(1,1)])
        plane = sh.box(-2,-2,2,2)
        cut = plane.difference(gap)
        self.assertEqual(pockets(cut,(0,0)),[dict(degrees=45.,xy_mm=[0.,0.])])
        self.assertEqual(pockets(cut.union(gap),(0,0)),[])

    def test_traces_with_overlapping_end_caps(self):
        center = (0,0)
        hairpin = sh.LineString([(2,0),center,(2,2)])
        self.assertEqual([s['degrees'] for s in pockets(hairpin.buffer(.1),center)],[45.])
        # Shorten both arms until they overlap across the full length.
        stub = sh.LineString([(.03,0),center,(.03,.03)])
        self.assertFalse(any(s['degrees']<50 for s in pockets(stub.buffer(.1),center)))


if __name__=='__main__':
    unittest.main()
