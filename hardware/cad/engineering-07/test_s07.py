"""Run with Python 3, scipy and numpy. All board checks use saved KiCad results."""

from pathlib import Path
from hashlib import sha256
import json
import unittest
import numpy as np
from bench import analyse, timing

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads((HERE / path).read_text())


def sha(path):
    return sha256((HERE / path).read_bytes()).hexdigest()


class Revision(unittest.TestCase):
    def test_boards(self):
        signal = sha("signal/signal_main.kicad_pcb")
        power = sha("../p06_contact_trial/power/power_protection.kicad_pcb")
        audit = read("audit.json")
        for key in [audit["after_sha256"], audit["turns"]["board_sha256"], audit["planes"]["signal_sha256"]]:
            self.assertEqual(key, signal)
        self.assertEqual(read("assembly.json")["boards"], dict(signal=signal, power=power))
        for feed in read("feeds.json").values():
            self.assertEqual(feed["board_sha256"], power)
        self.assertEqual(audit["before_sha256"], sha("../ess9292_routing/signal/signal_main.kicad_pcb"))

    def test_native_reports(self):
        for name in ["drc", "reload"]:
            data = read("signal/" + name + ".json")
            for k in ["ignored_checks", "violations", "unconnected_items", "schematic_parity"]:
                self.assertEqual(data[k], [])
        erc = read("signal/erc.json")
        self.assertFalse(erc["ignored_checks"])
        self.assertTrue(erc["sheets"])
        for sheet in erc["sheets"]:
            self.assertEqual(sheet["violations"], [])

    def test_copper(self):
        data = read("audit.json")
        self.assertEqual((data["netted_pads"], data["unchanged_groups"]), (1680, 433))
        self.assertEqual(data["turns"]["exposed"], 0)
        self.assertEqual(sum(data["land_bores"].values()), 30)
        self.assertEqual(data["land_bores"]["A_U201.49"], 9)
        self.assertEqual(len(data["capacitors"]), 9)
        for cap in data["capacitors"].values():
            self.assertGreaterEqual(cap["minimum_land_to_drill_mm"], 0.2)
            self.assertLess(cap["ground_pad_to_nearest_In1_via_mm"], 2)

    def test_references(self):
        for n, refs in [(6, [203, 204]), (14, [212, 213]), (21, [214, 215]), (23, [209]), (24, [210, 211])]:
            row = read("audit.json")["paths"][str(n)]
            for i in refs:
                cap = f"A_C{i}.1"
                new = row["after"][cap]
                self.assertLess(new["planar_mm"], row["before"][cap]["planar_mm"])
                self.assertLess(new["planar_mm"], 6 if n >= 23 else 4)
                self.assertLessEqual(new["via_count"], 1)

    def test_planes(self):
        data = read("audit.json")["planes"]
        for l in ["In1.Cu", "In4.Cu"]:
            self.assertEqual(data["nominal_ground_mm2"][l], 49)
        screened = [r for r in data["nearby"] if "full_ground_layers" in r]
        self.assertTrue(screened)
        self.assertTrue(all(r["full_ground_layers"] for r in screened))
        self.assertLessEqual(read("audit.json")["paths"]["35"]["after"]["A_J203.5"]["via_count"], 2)

    def test_fit(self):
        data = read("assembly.json")
        self.assertFalse(data["installed_fit_verified"])
        self.assertEqual(len(data["changed_poses"]), 14)
        for a, b, area, depth in data["intersections"]:
            self.assertFalse({a, b} & data["changed_poses"].keys())

    def test_power(self):
        feeds = read("feeds.json")
        hot = {
            (r["outer_um"], r["inner_um"], r["wall_um"]): r["milliohms_85C"]
            for r in feeds["analog"]["cases"]
            if r["pitch_mm"] == 0.05
        }
        self.assertGreater(hot[35, 35, 25], 1)
        self.assertGreater(hot[70, 70, 25], 1)
        self.assertLess(hot[85, 70, 50], 0.8)
        self.assertTrue(feeds["digital"]["parallel_cases"])
        self.assertLess(max(r["milliohms_85C"] for r in feeds["digital"]["parallel_cases"]), 1)


class Instruments(unittest.TestCase):
    def test_audio(self):
        t = 2 * np.pi * 997 * np.arange(48000) / 48000
        x = 0.4 * np.sin(t)
        y = np.column_stack([x + 0.00004 * np.sin(2 * t), x * 1e-5])
        for sample, channel in [(y, "left"), (y[:, ::-1], "right")]:
            result = analyse(sample, channel)
            self.assertAlmostEqual(result["thd_percent"], 0.01)
            self.assertAlmostEqual(result["thdn_percent"], 0.01)
            self.assertAlmostEqual(result["crosstalk_dbr"], -100)
        self.assertAlmostEqual(analyse(y, "silence")["noise_dbfs"][1], 20 * np.log10(4e-6))

    def test_invalid_capture(self):
        for bad in [
            np.ones((48000, 2)),
            np.zeros((48000, 2)),
            np.zeros((47100, 2)),
            np.full((48000, 2), np.nan),
        ]:
            with self.assertRaises(ValueError):
                analyse(bad, "left")

    def test_counters(self):
        self.assertTrue(timing(1000, 2400, 0)["within_f06_guard"])
        self.assertFalse(timing(1000, 2401, 1)["within_f06_guard"])
        with self.assertRaises(ValueError):
            timing(0, 0, 0)


if __name__ == "__main__":
    unittest.main()
