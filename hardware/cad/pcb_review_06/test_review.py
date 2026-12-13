"""Check the S06 and P06 review artifacts without a KiCad installation."""

import unittest
from collections import Counter
from hashlib import sha256
from xml.etree import ElementTree

import shapely as sh
from contacts import draw
from fit import BASE, HERE, P, read, rectangle

FIT = read(HERE / "fit.json")
SIGNAL = read(HERE / "codec.json")


class Review(unittest.TestCase):
    def test_revision(self):
        pair = read(BASE / "pair.json")
        for board, report in [("signal", SIGNAL), ("power", FIT)]:
            pcb = BASE / board / pair[board]["file"]
            digest = sha256(pcb.read_bytes()).hexdigest()
            self.assertEqual(digest, report[board + "_sha256"])
            self.assertEqual(digest, pair[board]["sha256"])
        self.assertFalse(FIT["installed_fit_verified"] or FIT["thermal_performance_verified"])
        self.assertFalse(SIGNAL["signal_integrity_verified"] or SIGNAL["actual_package_present"])

    def test_body_clearances(self):
        self.assertEqual(len(FIT["gaps"]), 3)
        for item in FIT["gaps"]:
            a, b = (sh.geometry.shape(FIT["bodies"][r]) for r in item["parts"])
            self.assertAlmostEqual(a.distance(b), item["nominal_body_gap_mm"], delta=0.00001)
            self.assertGreater(a.distance(b), item["courtyard_gap_mm"])
            self.assertGreaterEqual(item["courtyard_gap_mm"], 0.12)

    def test_minimum_and_hole(self):
        self.assertIsNone(rectangle(sh.box(0, 0, 2, 1.4), 0, (1, 0.7)))
        exact = rectangle(sh.box(0, 0, 1.5, 1.5), 0, (0.75, 0.75))
        self.assertEqual(exact["area_mm2"], 2.25)
        ring = sh.box(0, 0, 6, 4).difference(sh.box(2, 1, 4, 3))
        result = rectangle(ring, 0, (3, 2))
        self.assertEqual(result["area_mm2"], 8)
        self.assertTrue(ring.covers(sh.box(*result["bounds_mm"])))
        self.assertIsNone(rectangle(ring, 0, (3, 2), require_center=True))

    def test_contact_limits(self):
        options = read(P / "contact-options.json")["options"]
        contacts = FIT["contacts"]
        self.assertEqual(set(options), set(contacts))
        self.assertEqual(len(contacts), 10)
        for ref, record in contacts.items():
            patch = sh.geometry.shape(options[ref]["polygon"])
            self.assertGreaterEqual(record["base_clearance_mm"], 0.30)
            self.assertEqual(set(record["cases"]), {"0.00", "0.10", "0.15", "0.25"})
            for key, result in record["cases"].items():
                offset = float(key)
                self.assertEqual(result is None, ref in {"P_U101", "P_U22"} and offset > 0)
                if result is None:
                    continue
                a, b, c, d = result["bounds_mm"]
                self.assertGreaterEqual(min(c - a, d - b), 1.50 - 1e-7)
                self.assertAlmostEqual((c - a) * (d - b), result["area_mm2"])
                envelope = sh.box(a - offset, b - offset, c + offset, d + offset)
                self.assertTrue(patch.buffer(1e-7).covers(envelope), ref)
                core = sh.box(a + offset, b + offset, c - offset, d - offset)
                self.assertEqual(
                    core.buffer(1e-7).covers(sh.Point(record["center_mm"])),
                    result["center_covered_at_all_offsets"],
                )
            self.assertEqual(record["centered_015"] is not None, ref in {"P_U1", "P_U7", "P_U23", "P_U102"})

    def test_drawing(self):
        svg, scad = draw()
        ElementTree.fromstring(svg)
        self.assertEqual(svg, (HERE / "contacts.svg").read_text())
        self.assertEqual(scad, (HERE / "contacts.scad").read_text())
        self.assertEqual(scad.count(" square("), 8)

    def test_separation(self):
        self.assertEqual(len(SIGNAL["analog_nets"]), 52)
        self.assertEqual(len(SIGNAL["digital"]), 10)
        order = SIGNAL["layer_order"]
        self.assertEqual(len(order), 8)
        for layer in ["In1.Cu", "In4.Cu", "B.Cu"]:
            self.assertEqual(SIGNAL["nominal_ground_mm2"][layer], 49)
        count = Counter()
        gaps = []
        for r in SIGNAL["nearby"]:
            if r["projected_gap_mm"] > 0:
                gaps.append(r["projected_gap_mm"])
                continue
            count[r["digital"]] += 1
            lo, hi = sorted([order.index(r["layer"]), order.index(r["side"])])
            self.assertTrue(r["full_ground_layers"])
            self.assertTrue(set(r["full_ground_layers"]) <= set(order[lo + 1 : hi]))
            self.assertGreater(r["projected_overlap_mm2"], 0)
        self.assertEqual(count, {"LINK_ADC_DATA": 6, "LINK_BCLK": 6, "LINK_WS": 10})
        self.assertEqual(len(gaps), 4)
        self.assertAlmostEqual(min(gaps), 0.225)

    def test_render_assets(self):
        folder = HERE.parents[2] / "docs/assets/hardware"
        for view in ("s06-p06-front", "s06-p06-back", "s06-detail", "p06-detail"):
            img = (folder / f"afx1000-{view}.jpg").read_bytes()
            self.assertTrue(img.startswith(b"\xff\xd8") and img.endswith(b"\xff\xd9"))
            self.assertIn(b"Blender:", img[:1024])


if __name__ == "__main__":
    unittest.main()
