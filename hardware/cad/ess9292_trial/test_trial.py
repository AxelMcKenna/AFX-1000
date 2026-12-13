"""Portable checks for the trial kit. No KiCad installation required."""

import json
import unittest
from hashlib import sha256
from itertools import combinations
from math import hypot

import footprint as f

review = json.loads((f.HERE / "review.json").read_text())


class Trial(unittest.TestCase):
    def test_library(self):
        self.assertEqual(f.MOD.read_text(), f.module())
        self.assertEqual(sha256(f.MOD.read_bytes()).hexdigest(), review["footprint_sha256"])
        self.assertIn("TRIAL_ONLY_UNVERIFIED", f.NAME)
        self.assertIn("exclude_from_pos_files exclude_from_bom", f.module())
        self.assertEqual(f.module().count('(pad "'), 65)
        self.assertEqual(f.module().count('(layers "F.Paste")'), 16)

    def test_top_view(self):
        pads = list(f.pads())
        self.assertEqual([p[0] for p in pads], list(range(1, 50)))
        self.assertEqual(pads[-1], (49, 0, 0, 5.3, 5.3))
        corners = [
            (-3.44, -2.75),
            (-3.44, 2.75),
            (-2.75, 3.44),
            (2.75, 3.44),
            (3.44, 2.75),
            (3.44, -2.75),
            (2.75, -3.44),
            (-2.75, -3.44),
        ]
        self.assertEqual([p[1:3] for p in pads[:48] if p[0] % 12 in (0, 1)], corners)
        for (n, x, y, w, h), (m, u, v, a, b) in combinations(pads, 2):
            # Axis-aligned rounded rectangles are inner rectangles expanded by their corner radii.
            dx = abs(x - u) - (w + a) / 2
            dy = abs(y - v) - (h + b) / 2
            self.assertGreaterEqual(hypot(max(0, dx), max(0, dy)), 0.20)
            radii = sum(0.05 for pad in (n, m) if pad != 49)
            self.assertGreaterEqual(hypot(max(0, dx + radii), max(0, dy + radii)) - radii, 0.25 - 1e-8)

    def test_paste(self):
        self.assertEqual(len(set(f.windows())), 16)
        self.assertEqual(len(set(f.via_sites())), 9)
        for x, y in f.windows():
            self.assertLess(max(abs(x), abs(y)) + f.WINDOW / 2, f.EP / 2)
            for a, b in f.via_sites():
                gap = (
                    hypot(max(abs(a - x) - f.WINDOW / 2, 0), max(abs(b - y) - f.WINDOW / 2, 0)) - f.DRILL / 2
                )
                self.assertGreater(gap, 0.1)

    def test_saved_results(self):
        pins = review["schematic_pins"]
        self.assertEqual(len(pins), 49)
        self.assertEqual(pins["49"][1], pins["29"][1])
        self.assertEqual(pins["49"][1], "LINK_AGND")
        self.assertEqual(
            {int(i) for i, (_, net) in pins.items() if not net}, {11, 34, 36, 39, 40, 41, 42, 43}
        )
        for key in ["violations", "unconnected_items", "ignored_checks"]:
            self.assertEqual(review["isolated_footprint_drc"][key], [])
        screen = review["s06_overlay"]
        self.assertEqual(screen["keepouts_intact"], 2)
        self.assertTrue(all(screen["saved_ground_covers_body"].values()))
        for key in ["land_to_fixed_front_mm", "via_annulus_to_fixed_non_ground_mm"]:
            self.assertGreaterEqual(screen[key], 0.2)


if __name__ == "__main__":
    unittest.main()
