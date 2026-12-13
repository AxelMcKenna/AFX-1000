"""Portable regression checks for the experimental codec project."""

import hashlib
import json
import math
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRIAL = ROOT / "signal"
BASE = ROOT.parent / "engineering-06/signal"
LANDS = ROOT.parent / "ess9292_trial"
FP = "ES9292QPRO_TRIAL_ONLY_UNVERIFIED"
PCB = "signal_main.kicad_pcb"


def read(p):
    return json.loads(p.read_text())


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


DATA = read(TRIAL / "audit.json")
META = read(LANDS / "review.json")


class Routing(unittest.TestCase):
    def test_immutable_inputs(self):
        self.assertEqual(digest(TRIAL / PCB), DATA["board_sha256"])
        self.assertEqual(digest(ROOT / "routes.json"), DATA["routes_sha256"])
        self.assertEqual(digest(BASE / PCB), DATA["source_sha256"])
        self.assertEqual(digest(BASE / PCB), META["s06_sha256"])
        for folder in [TRIAL / "libraries", LANDS]:
            self.assertEqual(digest(folder / "Trial.pretty" / (FP + ".kicad_mod")), META["footprint_sha256"])
        for pattern in ("libraries/**/*", "*.kicad_dru", "*.kicad_pro", "sym-lib-table", "*.kicad_sch"):
            for p in BASE.glob(pattern):
                if p.is_file() and p.name != "A_codec.kicad_sch":
                    self.assertEqual(digest(TRIAL / p.relative_to(BASE)), digest(p), str(p))

    def test_only_trial_instance_changes(self):
        source = (BASE / "A_codec.kicad_sch").read_text()
        text = (TRIAL / "A_codec.kicad_sch").read_text()
        i = text.index('(property "Reference" "A_U201"')
        j = text.rindex("(in_bom no)", 0, i)
        self.assertEqual(
            text[:j]
            + text[j:]
            .replace("(in_bom no)", "(in_bom yes)", 1)
            .replace('(property "Footprint" "Trial:' + FP + '"', '(property "Footprint" ""', 1),
            source,
        )
        self.assertIn("Trial.pretty", (TRIAL / "fp-lib-table").read_text())
        board = (TRIAL / PCB).read_text()
        self.assertIn("DO NOT FABRICATE", board)
        self.assertIn("(attr smd exclude_from_pos_files exclude_from_bom)", board)
        for key in DATA["connectivity"]["reservation_keepouts_removed"]:
            self.assertNotIn(key, board)
            self.assertIn(key, (BASE / PCB).read_text())

    def test_reports(self):
        for name in ["drc", "reload", "erc"]:
            r = read(TRIAL / (name + ".json"))
            self.assertEqual(r["ignored_checks"], [])
            self.assertEqual(set(r["included_severities"]), {"error", "warning", "exclusion"})
            if name == "erc":
                self.assertTrue(r["sheets"])
                self.assertFalse(any(sheet["violations"] for sheet in r["sheets"]))
            else:
                for key in ["schematic_parity", "unconnected_items", "violations"]:
                    self.assertEqual(r[key], [])

    def test_nets_and_routes(self):
        data = DATA["connectivity"]
        self.assertEqual((data["connected"], data["no_connect"]), (41, [11, 34, 36, 39, 40, 41, 42, 43]))
        self.assertEqual((data["inherited_netted_pads"], data["inherited_groups"]), (1631, 425))
        desired = {pin: net for pin, (_, net) in META["schematic_pins"].items() if net and net != "LINK_AGND"}
        rows = read(ROOT / "routes.json")
        self.assertEqual({p: r["net"] for p, r in rows.items()}, desired)
        count = 0
        for pin, r in rows.items():
            added = DATA["layout"]["routes"][pin]
            length = 0
            vias = []
            for a, b in zip(r["path"], r["path"][1:]):
                if a[2] == b[2]:
                    length += math.dist(a[:2], b[:2])
                    self.assertNotEqual(a, b)
                else:
                    self.assertEqual(a[:2], b[:2])
                    vias.append(a[:2])
            self.assertEqual(round(length, 4), added["length_mm"])
            self.assertEqual(vias, added["via_positions_mm"])
            count += len(vias)
        self.assertEqual(count, 48)
        for pin, n in [("26", 0), ("31", 1), ("32", 1), ("33", 1)]:
            route = DATA["layout"]["routes"][pin]
            self.assertEqual(len(route["via_positions_mm"]), n)
            self.assertLess(route["length_mm"], 8)

    def test_ground_and_clearance(self):
        layout = DATA["layout"]
        for layer in ["In1.Cu", "In4.Cu"]:
            self.assertEqual(layout["body_ground_coverage_mm2"][layer], 49)
        ground = layout["ground_vias"]
        ep = [r for r in ground if r["exposed_pad"]]
        self.assertEqual((len(ep), len(ground) - len(ep)), (9, 9))
        self.assertTrue(all({"In1.Cu", "In4.Cu"} <= set(r["center_in_fill"]) for r in ground))
        self.assertTrue(all(r["annulus_overlap_mm2"]["B.Cu"] > 0 for r in ep))
        self.assertEqual([r["xy_mm"] for r in ep if not r["annulus_overlap_mm2"]["In6.Cu"]], [[93.36, 73.36]])
        self.assertGreater(layout["min_drill_to_other_lands_mm"], 0.35)
        self.assertGreater(layout["min_reference_box_to_via_drill_mm"], 0.5)


if __name__ == "__main__":
    unittest.main()
