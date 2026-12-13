"""Numerical controls and contact schedule invariants. Run after build.py and thermal.py."""

import csv
import unittest
from hashlib import sha256

import numpy as np
from converter import reduce_row, study
from design import GEL, HERE, PCB, REGISTRATION, SPREAD, THICK, WINDOW, read, sections
from post import post_resistance
from thermal import resistance, solve

D = read(HERE / "layout.json")
T = read(HERE / "thermal.json")


class Cooling(unittest.TestCase):
    def test_board_sweep(self):
        receiving = read(HERE.parent / "qualification/receiving.json")
        self.assertEqual(D["boards"]["power"], receiving["sha256"])
        self.assertEqual(len(D["contacts"]), 10)
        for name, c in D["contacts"].items():
            if name == "P_U20":
                copper = read(HERE / "copper.json")
                self.assertEqual(copper["candidate"], D["power_derivative_sha256"])
                self.assertEqual(c["capped"], [[179.5, 133.8], [180.5, 133.8]])
                self.assertEqual(copper["uncapped_gap_mm"], 0.4)
                self.assertAlmostEqual(np.prod(c["size"]), copper["nominal_AGND_fill_mm2"])
                a, b, e, f = 175.9, 131.7, 181.3, 134.0
            else:
                a, b, e, f = receiving["thermal"][name]["bore_clear_option"]["bounds_mm"]
                self.assertGreaterEqual(c["bore_gap_min"], 0.30)
            x, y = c["center"]
            w, h = c["size"]
            margin = REGISTRATION + SPREAD
            self.assertGreaterEqual(
                min(x - w / 2 - a, e - x - w / 2, y - h / 2 - b, f - y - h / 2) + 0.15 + 1e-8, margin
            )

            stack = sections(name, c["size"])
            for low, high in zip(stack, stack[1:]):
                self.assertTrue(low[0] >= high[0] and low[1] >= high[1] and low[2] < high[2])
            self.assertAlmostEqual(stack[-1][2] + GEL, PCB)
            self.assertGreater(WINDOW, REGISTRATION)

    def test_fab_schedule(self):
        board = (HERE / "power/power_protection.kicad_pcb").read_bytes()
        self.assertEqual(sha256(board).hexdigest(), D["power_derivative_sha256"])
        with (HERE / "via-treatment.csv").open() as f:
            vias = list(csv.DictReader(f))
        self.assertEqual(
            [[float(v["x_mm"]), float(v["y_mm"])] for v in vias], D["contacts"]["P_U20"]["capped"]
        )
        for v in vias:
            record = board.split(v["uuid"].encode())[0].rsplit(b"(via\n", 1)[-1].decode()
            self.assertIn("(at %g %g)" % (float(v["x_mm"]), float(v["y_mm"])), record)
            self.assertIn('(net "PWR_AGND")', record)
            self.assertIn("(drill 0.3)", record)
        pins = read(HERE / "copper.json")["pins"]
        with (HERE / "control/probes.csv").open() as f:
            probes = list(csv.DictReader(f))
        self.assertEqual(len(probes), 2)
        for p in probes:
            header = pins[p["header"]][1]
            self.assertEqual(header[p["node_pin"]], "TEMP_" + p["channel"] + "_NODE")
            self.assertEqual(header[p["agnd_pin"]], "PWR_AGND")
            self.assertEqual(pins["F_U1"][1][p["mcu_pin"]], p["adc_net"])

    def test_threads(self):
        for engagement in (6 - 2.8, 8 - 5):
            self.assertGreaterEqual(engagement, 3)
            self.assertLess(engagement, THICK)

    def test_analytic_slab(self):
        for tip in ([2.0, 2.0], [2.2, 1.2]):
            self.assertAlmostEqual(
                post_resistance("control", tip, GEL, 6, 150, 3), resistance(np.prod(tip)), 5
            )

    def test_energy_and_convergence(self):
        self.assertAlmostEqual(T["landed_W"] + T["other_supply_W"], 10.55775668, 5)
        self.assertLess(T["mesh_delta_C"], 0.1)
        for case in T["cases"]:
            self.assertAlmostEqual(case["rejected_W"], T["landed_W"], 5)
        self.assertTrue(np.all(np.diff([c["peak_base_C"] for c in T["cases"]]) < 0))
        self.assertTrue(all(r["stack_K_W"] < r["ideal_filler_only_K_W"] for r in T["contacts"].values()))

    def test_steps(self):
        for ref in ["P_U101", "P_U20"]:
            row = T["contacts"][ref]
            self.assertLess(row["stack_K_W"], row["straight_K_W"])
            self.assertGreater(row["adverse_hot_face_at_h3_C"], row["hot_face_at_h5_C"])

    def test_targets(self):
        self.assertLessEqual(T["cases"][2]["peak_base_C"], 50)
        self.assertLessEqual(T["contacts"]["P_U20"]["hot_face_at_h5_C"], 65)
        self.assertLessEqual(T["contacts"]["P_U20"]["adverse_hot_face_at_h3_C"], 85)
        self.assertLessEqual(D["checks"]["sink_mass_g"], 650)
        self.assertGreaterEqual(D["checks"]["desk_gap_mm"], 8)

    def test_converter(self):
        row = dict(
            vin=12, iin=1.12, vout=5, iout=2.4, err_vin=0.01, err_iin=0.01, err_vout=0.01, err_iout=0.01
        )
        self.assertTrue(reduce_row(row)["within_loss_screen"])
        self.assertFalse(reduce_row(dict(row, err_iin=0.1))["within_loss_screen"])
        for vin in [-1, 0, float("nan"), float("inf"), 10.0]:
            with self.assertRaises(ValueError):
                reduce_row(dict(row, vin=vin))
        self.assertEqual(study()["loss_credit_in_thermal_model_W"], 0)
        self.assertAlmostEqual(
            study()["efficiency_percent_to_stage_W"]["85"], D["contacts"]["P_U20"]["watts"], 4
        )

    def test_zero_power(self):
        d = dict(D, contacts={k: dict(v, watts=0) for k, v in D["contacts"].items()})
        case, _ = solve(d, 5)
        self.assertAlmostEqual(case["peak_base_C"], T["ambient_C"])


if __name__ == "__main__":
    unittest.main()
