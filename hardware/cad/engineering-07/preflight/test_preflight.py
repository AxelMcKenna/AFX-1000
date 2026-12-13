"""Offline checks against reviewed native data. Run native checks separately on any layout change."""

import csv
import json
import unittest
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import manifest
import returns
import sourcing

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / name).read_text())


def rows(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


class Review(unittest.TestCase):
    def test_inputs(self):
        self.assertEqual(manifest.inventory(), read("manifest.json"))
        self.assertIn('AFX-1000   SIGNAL   S07"', returns.SOURCE.read_text())
        self.assertNotIn('SIGNAL   S06"', returns.SOURCE.read_text())

    def test_stitches(self):
        record = read("returns.json")
        self.assertEqual(record["parent"], sha256(returns.SOURCE.read_bytes()).hexdigest())
        with TemporaryDirectory() as tmp:
            board = returns.build(Path(tmp) / "S7R", restore=True)
            self.assertEqual(sha256(board.read_bytes()).hexdigest(), record["trial"])
            self.assertIn("S7R TRIAL", board.read_text())
        for name in ("refill", "reload"):
            report = read(name + ".json")
            for key in ("violations", "unconnected_items", "ignored_checks", "schematic_parity"):
                self.assertEqual(report[key], [])
        self.assertEqual(record["trial"], record["drills"]["board_sha256"])
        self.assertEqual(record["drills"]["total"], 1739)
        self.assertEqual(record["checked_fills"], 8)
        self.assertEqual(record["changed_fills"], [])
        self.assertEqual(record["planes"], ["In1.Cu", "In4.Cu", "In6.Cu"])
        self.assertEqual(set(record["sites"]), set(returns.SITES))
        for target, r in record["sites"].items():
            self.assertEqual(tuple(r["via_mm"]), returns.SITES[target])
            self.assertLess(r["nearest_after_mm"], r["nearest_before_mm"] / 2)
        base = read("../qualification/production.json")["signal"]
        for k, p in record["plotted"].items():
            self.assertCountEqual(p["intersecting_via_uuids"], base["plotted"][k]["intersecting_via_uuids"])

    def test_t4(self):
        t = read("t4.json")
        inspection = read("../cooling/t4/inspection.json")
        self.assertEqual(t["board_sha256"], inspection["board_sha256"])
        self.assertEqual(t["drills"]["board_sha256"], t["board_sha256"])
        self.assertEqual(t["drills"]["total"], 3459)
        self.assertEqual(t["through_vias"], 3253)
        self.assertEqual(t["native_and_refill_drc"], "clear")
        self.assertEqual(t["uniform_020_counts"], {"clearance": 16})
        self.assertTrue(all("actual 0.1500 mm" in r["description"] for r in t["uniform_020"]))
        self.assertEqual([v["type"] for v in t["erc"]], ["ground_pin_not_ground"] * 2)
        schedule = rows("../cooling/t4/via-treatment.csv")
        self.assertEqual(len(schedule), 3)
        special = inspection["new_via"]
        self.assertEqual([r["uuid"] for r in schedule if r["net"] == "PWR_V5_REG_SRC"], [special])
        self.assertEqual(set(t["plotted"]), {"F.Paste", "B.Paste", "F.Mask", "B.Mask"})
        for k, p in t["plotted"].items():
            self.assertEqual(p["intersecting_via_uuids"], [special] if k.startswith("B.") else [])
        via = next(v for v in t["contacts"] if v["via_uuid"] == special)
        self.assertEqual([(p["ref"], p["pin"]) for p in via["lands"]], [("P_C254", "1")])

    def test_precision_codes(self):
        for value in ("100", "250", "260.1k", "330k", "10.02k"):
            self.assertFalse(sourcing.plt0805(value + " 0.01% 5ppm"))
        for value, code in [("499", "4990"), ("10k", "1002"), ("28.7k", "2872"), ("260k", "2603")]:
            self.assertEqual(sourcing.plt0805(value + " 0.01% 5ppm"), "PLT0805Z" + code + "LST1")

    def test_inventory(self):
        parts = rows("parts.csv")
        keys = {(r["board"], r["ref"]) for r in parts}
        self.assertEqual(len(keys), len(parts))
        self.assertEqual(Counter(k for k, _ in keys), {"S07": 478, "T4": 1101})
        self.assertFalse(any(r["status"] == "mismatch" for r in parts))
        self.assertEqual([r["ref"] for r in parts if r["status"] == "ESS hold"], ["A_U201"])
        with (HERE / "sourcing.csv").open() as f:
            table = list(csv.reader(f))[1:]
        self.assertEqual(table, [[str(v) for v in group] for group in sourcing.groups(parts)])
        for r in parts:
            state, part, alt = sourcing.suggest(r)
            if state in ("mechanical", "PCB feature", "excluded", "ESS hold", "unresolved"):
                self.assertFalse(part or alt)
            if r["value"].startswith("Header"):
                self.assertFalse(part or alt)
        pins = rows("pins.csv")
        self.assertEqual(len(pins), 397)
        self.assertEqual(len({r["ref"] for r in pins}), 78)
        for p in pins:
            self.assertIn((p["board"], p["ref"]), keys)
        self.assertEqual([p["net"] for p in pins if p["ref"] == "D_J1005" and p["pin"] == "2"], ["LINK_BCLK"])

    def test_access(self):
        record = read("access.json")
        self.assertEqual(record["boards"], read("../assembly.json")["boards"])
        self.assertEqual(record["t4"], read("t4.json")["board_sha256"])
        self.assertEqual(record["boxes"], 2070)
        self.assertEqual(set(record["surfaces"]), {"frame", "T4 shell", "base_rear_panel", "cooling_fans"})
        vertical = record["vertical"]["first_contact_by_mesh_mm"]
        self.assertEqual(len(vertical), 61)
        self.assertEqual(
            {k: min(v.values()) for k, v in vertical.items() if min(v.values()) <= 10},
            {"M_J4": 6, "M_J3": 10, "A_J603": 7.5},
        )
        for name, surface in record["surfaces"].items():
            self.assertEqual(
                surface["installed"], ["I_J1 body", "I_S1 body"] if name == "base_rear_panel" else []
            )
            self.assertFalse(surface["drop_in_only"] or surface["extra_at_025"])


if __name__ == "__main__":
    unittest.main()
