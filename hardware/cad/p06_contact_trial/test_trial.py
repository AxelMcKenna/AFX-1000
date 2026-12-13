"""Regression checks for the saved P06 trial. Python standard library only."""

import json
import re
import unittest
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree

import build
import draw

HERE = Path(__file__).resolve().parent
TRIAL = HERE / "power"
DATA = json.loads((TRIAL / "audit.json").read_text())


def read(path):
    return json.loads(path.read_text())


def without_spreader_fill(text):
    """Permit the saved fill to differ only inside the local P_U101 ground zone."""
    start = text.index('(name "P_U101 rear ground spreader")')
    end = text.index("\n\t)\n", start)
    trimmed, count = re.subn(r"(?ms)^\t\t\(filled_polygon\n.*?^\t\t\)", "", text[start:end])
    if count != 1:
        raise ValueError("Expected one contiguous P_U101 ground spreader")
    return text[:start] + trimmed + text[end:]


class Trial(unittest.TestCase):
    def test_board(self):
        for folder, key in [(build.POWER, "source_sha256"), (TRIAL, "candidate_sha256")]:
            self.assertEqual(sha256((folder / build.PCB).read_bytes()).hexdigest(), DATA[key])
        self.assertEqual(DATA["source_sha256"], build.SOURCE_HASH)
        source = build.reroute((build.POWER / build.PCB).read_text())
        board = (TRIAL / build.PCB).read_text()
        self.assertIn("(filled_polygon", board)
        self.assertTrue(
            without_spreader_fill(source) == without_spreader_fill(board),
            "Additional changes outside the P_U101 spreader",
        )
        for key, n in dict(pads=3481, groups=734, vias=3252, zones=656).items():
            self.assertEqual(DATA["checks"][key], n)
        self.assertGreaterEqual(min(DATA["rear_courtyard_gap_mm"].values()), 0.14)
        self.assertGreaterEqual(min(DATA["via_drill_to_moved_pad_mm"].values()), 0.529)

    def test_project(self):
        for pattern in (
            "libraries/**/*",
            "symbols/**/*",
            "*.kicad_sch",
            "*.kicad_pro",
            "*.kicad_dru",
            "*-lib-table",
        ):
            for p in build.POWER.glob(pattern):
                if p.is_file():
                    self.assertTrue(p.read_bytes() == (TRIAL / p.relative_to(build.POWER)).read_bytes(), p)

    def test_native_reports(self):
        for report in ["drc.json", "reload.json", "erc.json"]:
            baseline = read(build.POWER / report)
            actual = read(TRIAL / report)
            for row in (baseline, actual):
                row.pop("date")
            self.assertEqual(actual, baseline)
            self.assertEqual(actual["ignored_checks"], [])
            if report != "erc.json":
                for key in ["violations", "unconnected_items", "schematic_parity"]:
                    self.assertEqual(actual[key], [])

    def test_geometry(self):
        rows = DATA["contacts"]
        self.assertEqual(len(rows), 10)
        self.assertEqual(sum(r["rectangle"]["center_covered_at_all_offsets"] for r in rows.values()), 4)
        for row in rows.values():
            self.assertGreaterEqual(row["available_mm2"], row["before_mm2"])
            self.assertGreaterEqual(row["swept_clearance_mm"], 0.3)
            self.assertGreaterEqual(min(row["rectangle"]["size_mm"]), 1.5)
        for ref in ["P_U101", "P_U22"]:
            row = rows[ref]
            self.assertGreater(row["available_mm2"], row["before_mm2"])
            trial = row["insulator"]
            self.assertGreaterEqual(min(trial["clearance_mm"], trial["min_drill_edge_clearance_mm"]), 0.3)
            x, y, X, Y = trial["bounds_mm"]
            self.assertGreaterEqual(min(X - x, Y - y), 1.5)
        self.assertEqual(rows["P_U101"]["insulator"]["saved_ground_fill_overlap_mm2"], 3.75)
        self.assertEqual(rows["P_U22"]["insulator"]["saved_ground_fill_overlap_mm2"], 0)
        self.assertEqual(
            rows["P_U22"]["insulator"]["traces_in_swept_area"],
            ["/P_power_supply/P03_ANA_SET", "PWR_V2V5_AUX"],
        )
        for flag in ("thermal_performance_verified", "installed_fit_verified", "isolation_verified"):
            self.assertFalse(DATA[flag])

    def test_drawings(self):
        ElementTree.parse(HERE / "contacts.svg")
        self.assertEqual(draw.draw(DATA), (HERE / "contacts.svg").read_text())
        self.assertEqual(draw.scad(DATA), (HERE / "contacts.scad").read_text())


if __name__ == "__main__":
    unittest.main()
