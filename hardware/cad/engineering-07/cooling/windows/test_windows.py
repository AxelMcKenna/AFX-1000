import unittest

import numpy as np
from board import BASE, HERE, PCB, WINDOWS, digest, layout
from model import K_MASK, MASK, POST, REG, film, fraction, post_resistance, read


class Windows(unittest.TestCase):
    def test_artwork(self):
        d = read(HERE / "audit.json")
        self.assertEqual(d["source_sha256"], digest(BASE / PCB))
        from hashlib import sha256

        self.assertEqual(d["trial_sha256"], sha256(layout().encode()).hexdigest())
        self.assertEqual(set(d["openings"]), set(WINDOWS))
        for ref, o in d["openings"].items():
            self.assertEqual(tuple(o["bounds_mm"]), WINDOWS[ref])
            self.assertGreater(o["ground_edge_margin_mm"], 0.10)
            self.assertGreater(o["nominal_bore_clearance_after_mask_error_mm"], 0.2)
            self.assertGreater(o["mask_web_mm"], 0.2)
            self.assertGreater(o["paste_clearance_mm"], 0.2)
        self.assertEqual(d["mask_edge_budget_mm"], REG)

    def test_native_reports(self):
        for name in ("saved.json", "refill.json"):
            data = read(HERE / name)
            for field in ("ignored_checks", "violations", "unconnected_items", "schematic_parity"):
                self.assertEqual(data[field], [])

    def test_controls(self):
        # Uniform straight slab has an analytic solution for all 3 stackups.
        tip = [1.2, 1.6]
        all_open = (-5, -5, 5, 5)
        for win, m, extra in [(None, MASK, MASK / K_MASK), (all_open, MASK, MASK / 6), (None, 0, 0)]:
            r = post_resistance("control", tip, 0.15, 6, 150, 3, interface=film(win, m))
            expected = 1000 * (0.05 / 3 + 7.7 / 150 + 0.15 / 6 + extra) / np.prod(tip)
            self.assertAlmostEqual(r, expected, 5)

    def test_partial_cells(self):
        x, y = np.meshgrid(np.arange(10) * 0.1 + 0.05, np.arange(10) * 0.1 + 0.05)
        areas = fraction(x, y, 0.1, (0.075, 0.125, 0.925, 0.875))
        self.assertAlmostEqual(areas.sum() * 0.01, 0.85 * 0.75)
        self.assertTrue((areas >= 0).all() and (areas <= 1).all())

    def test_offset_sweep(self):
        data = read(HERE / "model.json")
        self.assertEqual(data["mask_mm"], MASK)
        self.assertEqual(data["mask_edge_budget_mm"] + data["post_edge_budget_mm"], REG + POST)
        self.assertEqual(set(data["contacts"]), set(WINDOWS))
        for ref, item in data["contacts"].items():
            for key, row in item.items():
                self.assertEqual(len(row["samples"]), 5)
                self.assertLessEqual(row["gap_inside_window_mm"], 0.23)
                for s in row["samples"]:
                    self.assertGreater(s["overlap_mm2"], 0)
                    self.assertLess(s["copper_C"], row["masked_C"])
                    self.assertGreater(s["copper_C"], row["local_plate_C"])
            self.assertGreater(item["adverse"]["max_sample_C"], item["nominal"]["max_sample_C"])

    def test_convergence(self):
        c = read(HERE / "convergence.json")
        self.assertEqual(set(c), set(WINDOWS))
        for row in c.values():
            self.assertLess(row["change_C"], 0.25)


if __name__ == "__main__":
    unittest.main()
