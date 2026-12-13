"""Run with NumPy, Shapely and SciPy. No supplier or hardware acceptance is implied."""

import json
import sys
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from contact_map import draw
from fit import floor_at, screen
from prototype import clock, power, stimuli
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from bench import analyse  # noqa: E402


def read(name):
    return json.loads((HERE / name).read_text())


class Qualification(unittest.TestCase):
    def test_revisions(self):
        paths = {
            "signal": "../signal/signal_main.kicad_pcb",
            "power": "../../p06_contact_trial/power/power_protection.kicad_pcb",
        }
        digests = {k: sha256((HERE / p).read_bytes()).hexdigest() for k, p in paths.items()}
        self.assertEqual(read("fit.json")["boards"], digests)
        self.assertEqual(read("receiving.json")["sha256"], digests["power"])
        self.assertEqual(read("construction.json")["power_sha256"], digests["power"])
        self.assertEqual(read("signal_integrity.json")["sha256"], digests["signal"])
        for role, r in read("production.json").items():
            self.assertEqual(r["drills"]["board_sha256"], digests[role])
            self.assertEqual(r["native_and_refill_drc"], "clear")

    def test_process(self):
        for role, r in read("production.json").items():
            signal = role == "signal"
            self.assertEqual(r["drills"]["total"], 1737 if signal else 3458)
            self.assertEqual(r["through_vias"], 1391 if signal else 3252)
            self.assertEqual(len(r["erc"]), 0 if signal else 2)
            self.assertEqual(r["uniform_020_counts"], {"clearance": 22 if signal else 16})
            self.assertTrue(all("actual 0.1500 mm" in v["description"] for v in r["uniform_020"]))
            codec = {
                v["via_uuid"]
                for v in r["contacts"]
                if any(p["ref"] == "A_U201" and p["pin"] == "49" for p in v["lands"])
            }
            self.assertEqual(len(codec), 9 if signal else 0)
            for layer, p in r["plotted"].items():
                self.assertEqual(set(p["intersecting_via_uuids"]), codec if layer == "F.Mask" else set())
                if layer.endswith("Paste"):
                    self.assertGreater(p["minimum_drill_edge_gap_mm"], 0.10)

    def test_stacks(self):
        stacks = read("construction.json")
        for name, n in [("signal", 8), ("power", 10)]:
            row = stacks[name]
            a, b = row["copper_um"], row["dielectric_um"]
            self.assertEqual((len(a), len(b)), (n, n - 1))
            self.assertEqual((a, b), (a[::-1], b[::-1]))
            self.assertEqual(sum(a + b), 1600)
        for name in ["analog", "digital"]:
            (fine,) = [v for v in stacks[name] if v["pitch_mm"] == 0.05]
            self.assertLess(fine["milliohms_85C"], 1)
            self.assertEqual(fine["wall_um"], 40)
        self.assertGreater(stacks["analog"][1]["milliohms_85C"], 1)
        for case in read("signal_integrity.json")["summary"].values():
            self.assertEqual(case["cases"], 108)
            self.assertEqual(case["multiple_crossings"], 0)

    def test_fit(self):
        fit = read("fit.json")
        self.assertEqual(len(fit["meshes"]), 34)
        self.assertEqual(fit["box_count"], 2070)
        hits = [a.split()[0] for row in fit["meshes"].values() for a in row["surface_hits"]]
        self.assertCountEqual(hits, ["I_J1", "I_S1"])
        r = read("receiving.json")
        self.assertEqual(len(r["fab_outline_gaps_mm"]), 5)
        self.assertGreaterEqual(min(r["fab_outline_gaps_mm"].values()), 1)
        self.assertTrue(all(v["first_surface_hit_expansion_mm"] >= 0.25 for v in r["rear_panel"].values()))
        self.assertEqual(len(r["thermal"]), 10)
        for k, v in r["thermal"].items():
            self.assertEqual(fit["thermal"][k]["sampled_shell_gaps_mm"], [5.1] * 9)
            self.assertGreaterEqual(v["bore_clear_option"]["bore_clearance_mm"], 0.30)
        self.assertEqual(draw(), (HERE / "contacts.svg").read_text())

    def test_projection(self):
        tri = np.array([[[0.0, 0, 2], [5, 0, 2], [0, 5, 2]]])
        lo = np.array([[0.4, 0.4, 1], [3, 3, 1], [0.4, 0.4, 3]])
        self.assertEqual(screen(tri, lo, lo + [0.1, 0.1, 1.5]), {0})
        self.assertEqual(floor_at(tri, 0.5, 0.5, 6.0), 4.0)

    def test_stimulus(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "audio"
            stimuli(folder)
            for role in ("left", "right", "silence"):
                fs, a = wavfile.read(folder / (role + ".wav"))
                self.assertEqual((fs, a.shape), (48000, (480000, 2)))
                row = analyse(a[:fs] / 2**31, role)
                if role == "silence":
                    self.assertEqual(row["noise_dbfs"], [None, None])
                else:
                    self.assertAlmostEqual(row["fundamental_dbfs"], -12, places=5)

    def test_csv(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "scope.csv"
            t = np.arange(101)
            np.savetxt(
                path,
                np.c_[t, (t % 10 >= 5), (t % 20 >= 10)],
                delimiter=",",
                comments="",
                header="time_ns,clock_V,data_V",
            )
            result = clock(path, 0.5, "rising")
            self.assertEqual((result["min_setup_ns"], result["min_hold_ns"]), (5, 5))
            np.savetxt(
                path,
                np.c_[t, np.ones_like(t), t * 0 + 5, t * 0 + 4.999],
                delimiter=",",
                comments="",
                header="time_s,feed_A,source_V,load_V",
            )
            self.assertAlmostEqual(power(path)["milliohms"][1], 1)
            with self.assertRaises(ValueError):
                clock(path, 0.5, "rising")


if __name__ == "__main__":
    unittest.main()
