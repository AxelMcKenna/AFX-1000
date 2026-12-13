"""Regression checks. All witness data below is synthetic."""

import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import project
from fit import CONTACTS, FIELDS, WINDOWS, check
from screen import film, post_resistance, slab
from shoulders import BASES, ROOT, offset, profile, read


class Electrical(unittest.TestCase):
    def test_reports(self):
        for name in ("saved", "refill"):
            report = read(ROOT / (name + ".json"))
            for field in ("unconnected_items", "schematic_parity", "ignored_checks", "violations"):
                self.assertEqual(report[field], [])
        report = read(ROOT / "erc.json")
        project.verify_erc(report)
        report["ignored_checks"].append("ground_pin_not_ground")
        with self.assertRaises(ValueError):
            project.verify_erc(report)

    def test_process(self):
        inspection = read(ROOT / "inspection.json")
        with (ROOT / "via-treatment.csv").open() as f:
            process = {row["uuid"]: row for row in csv.DictReader(f)}
        self.assertEqual(len(process), 3)
        self.assertEqual(inspection["new_via"], project.ID)
        via = process[project.ID]
        self.assertEqual([float(via[k]) for k in ["x_mm", "y_mm"]], inspection["xy_mm"])
        self.assertIn(inspection["new_via"], project.source())
        self.assertGreaterEqual(min(inspection["kelvin"]["gap_to_other_feed_copper_mm"].values()), 0.20)
        self.assertEqual(
            {(c["net"], c["layer"]) for c in inspection["changed_fills"]},
            {("PWR_AGND", l) for l in ("In1.Cu", "In6.Cu", "In8.Cu")},
        )
        self.assertEqual(inspection["board_sha256"], read(ROOT / "feed.json")["board_sha256"])
        for ref, rail, caps in [("N_U19", "N19", ["N_C13", "N_C39"]), ("N_U24", "N12", ["N_C40", "N_C55"])]:
            data = inspection["reference_domains"][ref]
            self.assertEqual(data["nets"]["4"], f"PWR_{rail}_SOURCE")
            self.assertEqual(data["nets"]["5"], "PWR_AGND")
            self.assertEqual([pair["nearest_100nF"] for pair in data["pairs"]], caps)

    def test_weak_copper(self):
        results = read(ROOT / "corners.json")
        self.assertEqual(results["T4"]["sha256"], read(ROOT / "inspection.json")["board_sha256"])
        self.assertEqual(results["T3"]["sha256"], read(ROOT.parent / "windows/audit.json")["trial_sha256"])
        for old, new in zip(results["T3"]["rows"], results["T4"]["rows"], strict=True):
            self.assertLess(new["milliohms_85C"], old["milliohms_85C"])
            self.assertLess(new["peak_via_fraction"], old["peak_via_fraction"])
            self.assertEqual(new["milliohms_85C"] < 1, new["wall_um"] == 35)

    def test_restore(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "power"
            project.build(out, restore=True)
            self.assertEqual(
                project.board.digest(out / project.board.PCB), read(ROOT / "inspection.json")["board_sha256"]
            )


class Fit(unittest.TestCase):
    def setUp(self):
        self.rows = [
            dict(
                zip(
                    FIELDS,
                    [
                        ref,
                        "0.09",
                        "0.19",
                        "0.02",
                        "0.02" if ref in WINDOWS else "0",
                        "0.20",
                        "0.10",
                        "full",
                        "intact",
                    ],
                    strict=True,
                )
            )
            for ref in sorted(CONTACTS)
        ]

    def test_bounds(self):
        result = check(self.rows)
        self.assertFalse(any(row["issues"] for row in result.values()))
        self.assertEqual(result["P_U20"]["gap_bounds_mm"], ["0.07", "0.23"])
        for row in self.rows:
            row["gap_max_mm"] = "0.191"
        self.assertEqual({ref for ref, row in check(self.rows).items() if row["issues"]}, WINDOWS)

    def test_rework(self):
        for field, value in [
            ("gap_min_mm", "0.089"),
            ("spread_max_mm", "0.101"),
            ("edge_error_max_mm", "0.201"),
            ("imprint", "partial"),
            ("ceramic", "cracked"),
        ]:
            first = self.rows[0]
            self.assertTrue(check([{**first, field: value}] + self.rows[1:])[first["ref"]]["issues"])

    def test_invalid(self):
        with (ROOT / "fit-template.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r["ref"] for r in rows}, CONTACTS)
        for bad in [
            rows,
            self.rows[:-1],
            self.rows * 2,
            *[
                [{**self.rows[0], key: value}] + self.rows[1:]
                for key, value in [
                    ("gap_min_mm", "NaN"),
                    ("z_budget_mm", "0"),
                    ("gap_max_mm", "Infinity"),
                    ("recess_max_mm", "0.02"),
                ]
            ],
        ]:
            with self.assertRaises(ValueError):
                check(bad)


class Thermal(unittest.TestCase):
    def test_cad(self):
        cad = read(ROOT / "cad/layout.json")
        data = read(ROOT.parent / "layout.json")
        self.assertEqual(len(CONTACTS), 10)
        self.assertGreaterEqual(cad["checks"]["min_web_between_new_cuts_mm"], 2.20)
        for ref, c in data["contacts"].items():
            post = cad["posts"][ref]
            self.assertEqual(post["tip_xy_mm"], [round(v, 3) for v in c["center"]])
            self.assertEqual(post["base_xy_mm"], [round(a + b, 3) for a, b in zip(c["center"], offset(ref))])
            self.assertEqual(post["levels_wh_top_mm"], list(map(list, profile(ref, c["size"]))))
            if ref in BASES:
                for width, tip, shift in zip(BASES[ref][:2], c["size"], offset(ref)):
                    self.assertGreater(width, tip + 2 * abs(shift))

    def test_masked_slab(self):
        args = (0.15, 6, 150, 3)
        tip = (1.6, 2.9)
        r = post_resistance("P_U102", tip, *args, interface=film(None))
        self.assertAlmostEqual(r, slab(tip, args), places=5)

    def test_thermal(self):
        for case in read(ROOT / "screen.json")["cases"].values():
            rows = case["contacts"]
            self.assertEqual(set(rows), CONTACTS)
            self.assertAlmostEqual(
                sum(c["watts"] for c in rows.values()), case["plate"]["rejected_W"], places=6
            )
            for ref in BASES:
                self.assertLess(rows[ref]["T4_C"], rows[ref]["T3_C"] - 8)
                self.assertGreater(rows[ref]["dry_quarter_C"], rows[ref]["T4_C"] + 7)


if __name__ == "__main__":
    unittest.main()
