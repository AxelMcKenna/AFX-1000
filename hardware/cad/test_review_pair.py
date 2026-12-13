"""Portable checks for the two review projects. Run with Python 3.10 or later.

These tests check a frozen set of files, including the KiCad inputs and saved
reports. Re-run the native checks after edits. Success is not a manufacturing
release or a substitute for checking the actual PCB in KiCad.
"""
import hashlib
import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent
POWER = HERE / "power_completion" / "kelvin-01"
MOUNT = POWER.parent / "mount-clearance-01"
THERMAL = POWER.parent / "thermal-clearance-02"
PARENT = POWER.parent / "native-routes-0"
SIGNAL = HERE / "signal_completion" / "codec-support-01"


def read(folder, name):
    return json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pcb_digest(folder):
    path, = folder.glob("*.kicad_pcb")
    return digest(path)


class ReviewPair(unittest.TestCase):
    def test_project_files(self):
        # Pin libraries, net assignments, rules and native reports together.
        recorded = json.loads((HERE / "review-pair.json").read_text(encoding="utf-8"))
        found = {
            p.relative_to(HERE).as_posix(): digest(p)
            for folder in (POWER, SIGNAL)
            for p in folder.rglob("*")
            if p.is_file() and (p.suffix in {".json", ".kicad_pcb", ".kicad_sch",
                                           ".kicad_dru", ".kicad_sym", ".kicad_mod",
                                           ".kicad_pro"} or p.name.endswith("-lib-table"))
        }
        self.assertEqual(set(recorded), set(found))
        for path in recorded:
            self.assertEqual(recorded[path], found[path], path)

    def test_kicad(self):
        for folder in (POWER, SIGNAL):
            for name in ("drc", "reload", "erc"):
                report = read(folder, name)
                self.assertEqual(report["ignored_checks"], [])
                self.assertCountEqual(report["included_severities"], ["error", "warning", "exclusion"])
                if name == "erc":
                    issues = [v for s in report["sheets"] for v in s["violations"]]
                    self.assertEqual(len(issues), 2 if folder == POWER else 0)
                    for issue in issues:
                        self.assertEqual((issue["severity"], issue["type"]),
                                         ("warning", "ground_pin_not_ground"))
                    if folder == POWER:
                        self.assertCountEqual([v["items"][0]["description"].split()[1] for v in issues],
                                              ["N_U19", "N_U24"])
                    continue
                self.assertEqual(report["unconnected_items"], [])
                self.assertEqual(report["violations"], [])
                self.assertEqual(report["schematic_parity"], [] if folder == POWER else [{
                    "description": "Missing footprint A_U201 (ES9292QPRO)", "type": "missing_footprint",
                    "items": [], "severity": "warning",
                }])

    def test_pair_and_drills(self):
        pair = read(POWER, "pair")
        self.assertAlmostEqual(pair["outline_gap_mm"], 1.6)
        self.assertFalse(pair["assembly_fit_verified"])
        for side in pair["same_side_courtyards"].values():
            self.assertEqual(side["touching_or_overlapping"], 0)
        for folder, name, hits in [(POWER, "power", 3458), (SIGNAL, "signal", 1666)]:
            checksum = pcb_digest(folder)
            self.assertEqual(pair[name]["sha256"], checksum)
            self.assertEqual(read(folder, "lands")["sha256"], checksum)
            self.assertEqual(read(folder, "drill-export")["total"], hits)
            self.assertEqual(read(folder, "drill-export")["board_sha256"], checksum)
            plots = read(folder, "openings")
            self.assertEqual(plots["board_sha256"], checksum)
            self.assertEqual(set(plots["plotted_layer_check"]), {"F.Paste", "B.Paste", "F.Mask", "B.Mask"})
            for row in plots["plotted_layer_check"].values():
                self.assertEqual(row["drills_intersecting_openings"], 0)
                self.assertGreater(row["minimum_drill_edge_gap_mm"], .1)

    def test_power_connectivity(self):
        latest = read(MOUNT, "comparison")
        self.assertEqual(latest["parent_sha256"], pcb_digest(THERMAL))
        self.assertEqual(latest["board_sha256"], pcb_digest(MOUNT))
        self.assertEqual(latest["assigned_pads"], 3481)
        self.assertEqual(latest["physical_groups"], 734)
        self.assertEqual(latest["through_vias"], 3252)
        self.assertEqual(latest["unchanged_spreaders"], 6)
        self.assertEqual(latest["retained_spreader_vias"], 31)
        self.assertEqual(latest["keepouts"], 13)
        self.assertEqual(latest["moved_vias"], 13)
        self.assertEqual(latest["removed_tracks"], 81)
        self.assertEqual(latest["new_tracks"], 112)
        self.assertEqual({row["layer"] for row in latest["via_fill_contacts"]},
                         {"In1.Cu", "In6.Cu", "In7.Cu", "In8.Cu"})
        self.assertTrue(all(row["before"] and row["after"] for row in latest["via_fill_contacts"]))
        for row in latest["fills"]:
            self.assertEqual(row["lost"], [])
            self.assertEqual(row["splits"], 0)
        record = read(THERMAL, "comparison")
        self.assertEqual(record["parent_sha256"], pcb_digest(PARENT))
        self.assertEqual(record["board_sha256"], pcb_digest(THERMAL))
        self.assertEqual(record["assigned_pads"], 3481)
        self.assertEqual(record["physical_groups"], 734)
        self.assertEqual(record["unchanged_vias"], 3252)
        self.assertGreaterEqual(record["stationary_fill_contacts"], 3000)
        for row in record["fills"]:
            self.assertEqual(row["lost"], [])
            self.assertEqual(row["splits"], 0)
            if (row["layer"], row["net"]) == ("In8.Cu", "PWR_AGND"):
                self.assertGreaterEqual(row["area_delta_mm2"], 0)
            elif row["layer"] != "B.Cu":
                self.assertEqual(row["area_delta_mm2"], 0)
        for name in ("ports", "returns", "local-feed"):
            current, base = read(POWER, name), read(PARENT, name)
            self.assertEqual(current.pop("board_sha256"), pcb_digest(POWER))
            self.assertEqual(base.pop("board_sha256"), pcb_digest(PARENT))
            self.assertEqual(current, base)

    def test_kelvin(self):
        result = read(POWER, "comparison")
        self.assertEqual(result["board_sha256"], pcb_digest(POWER))
        self.assertEqual(result["parent_sha256"], pcb_digest(MOUNT))
        for field in ("assigned_pads", "physical_groups", "through_vias"):
            self.assertEqual(result[field], read(MOUNT, "comparison")[field])
        self.assertEqual(result["uninterrupted_ground_layers"], ["In1.Cu", "In8.Cu"])
        self.assertEqual(result["planar_length_mm"], 7.6577)
        gaps = result["gap_to_other_feed_copper_mm"]
        self.assertEqual(len(gaps), 10)
        self.assertGreaterEqual(min(gaps.values()), .2)
        setting = "/P_power_supply/P03_ANA_SET"
        self.assertCountEqual(list(result["changed_barrels"].values()),
                              [["PWR_AGND", setting], [setting, "PWR_V5_REG_SRC"]])
        self.assertFalse(any(r["splits"] for r in result["fills"]))
        lost = [(r["layer"], r["net"], xy) for r in result["fills"] for _, xy in r["lost"]]
        self.assertEqual(lost, [("F.Cu", "PWR_V5_REG_SRC", result["sense_xy_mm"]["B.Cu"][0])])

    def test_contact_options(self):
        result = read(POWER, "contact-options")
        self.assertEqual(result["board_sha256"], pcb_digest(POWER))
        self.assertEqual(result["freshness_key"], read(POWER, "envelopes")["freshness_key"])
        for flag in ("installed_fit_verified", "thermal_performance_verified", "electrical_isolation_verified"):
            self.assertFalse(result[flag])
        regions = result["options"]
        self.assertEqual(len(regions), 10)
        self.assertEqual({k for k, r in regions.items() if not r["patch_mm2"]}, {"P_U22", "P_U101"})
        self.assertEqual(sum(r["covers_device_center"] for r in regions.values()), 5)
        for row in regions.values():
            if row["patch_mm2"]:
                self.assertGreaterEqual(row["clearance_mm"], .30)
                self.assertLessEqual(row["patch_mm2"], row["original_mm2"])

    def test_codec_support(self):
        result = read(SIGNAL, "ground")
        self.assertEqual(result["parent"]["sha256"], pcb_digest(SIGNAL.parent / "native-routes-137"))
        self.assertEqual((result["assigned_pads"], result["physical_groups"]), (1631, 425))
        self.assertEqual(len(result["moved"]), 7)
        new = result["candidate"]["measurements"]
        old = result["parent"]["measurements"]
        for ref in result["moved"]:
            self.assertLess(new["pad1_to_body_mm"][ref], min(6.1, old["pad1_to_body_mm"][ref]))
        for layer in ("In4.Cu", "In6.Cu"):
            self.assertGreater(new["reference_area_mm2"][layer], old["reference_area_mm2"][layer])
        self.assertEqual(read(SIGNAL, "lands")["vias_intersecting_smd_land"], 21)
        self.assertGreater(read(POWER, "mounts")["boards"]["signal"]["minimum_conservative_gap_mm"]
                           ["D_H4"]["gap"], .07)

    def test_rail_estimates(self):
        current = read(POWER, "resistance")
        self.assertEqual(current["board_sha256"], pcb_digest(POWER))
        original = read(THERMAL, "resistance")
        # Moved bores change the mesh in all three measurement windows.
        # Check geometry-dependent results separately from the model inputs.
        results = {"milliohms_20C", "milliohms_85C", "peak_via_fraction", "peak_via_mm", "drop_mV_85C"}
        for name, finest in [("analog_local", .75381), ("analog_distribution", 1.20568),
                             ("fan", 5.66605)]:
            old, new = original[name]["cases"], current[name]["cases"]
            self.assertEqual(len(old), len(new))
            self.assertEqual(min(new, key=lambda x: x["pitch_mm"])["milliohms_85C"], finest)
            for a, b in zip(old, new):
                self.assertEqual({k: v for k, v in a.items() if k not in results},
                                 {k: v for k, v in b.items() if k not in results})
                self.assertGreater(b["milliohms_85C"], b["milliohms_20C"])
                self.assertLessEqual(b["peak_via_fraction"], 1.0)
                self.assertAlmostEqual(b["drop_mV_85C"],
                                       current[name]["example_current_A"] * b["milliohms_85C"],
                                       delta=.00001)

    def test_output_capacitors(self):
        old, new = read(POWER, "bypass")
        self.assertEqual(old["board_sha256"], pcb_digest(PARENT))
        self.assertEqual(new["board_sha256"], pcb_digest(POWER))
        self.assertEqual(new["local_net_vias"], 24)
        for ref in ("P_C37", "P_C38"):
            self.assertEqual(old["paths"][ref]["via_positions_mm"],
                             new["paths"][ref]["via_positions_mm"])
            self.assertGreaterEqual(new["paths"][ref]["rim_corridor_mm"],
                                    old["paths"][ref]["rim_corridor_mm"])

    def test_thermal_projection(self):
        report = read(POWER, "thermal-regions")
        self.assertEqual(report["board_sha256"], pcb_digest(POWER))
        self.assertFalse(report["installed_fit_verified"])
        self.assertEqual(report["unique_intersecting_courtyards"], 31)
        clear = {name for name, region in report["projected_regions"].items()
                 if not region["overlapping_back_courtyards_mm2"]
                 and not region["additional_gaps_below_0p15_mm"]}
        self.assertEqual(clear, {"P_U1", "P_U7", "P_U23", "P_U102"})
        margins = read(THERMAL, "comparison")["margins"]
        self.assertEqual(len(margins), 16)
        self.assertGreaterEqual(min(r["gap_mm"] for r in margins.values()), .15)

    def test_ground_spreaders(self):
        report = read(THERMAL, "spreaders")
        self.assertEqual(report["board_sha256"], pcb_digest(THERMAL))
        self.assertEqual(report["parent_sha256"], pcb_digest(POWER.parent / "thermal-clearance-01"))
        self.assertFalse(report["thermal_performance_verified"])
        self.assertEqual(set(report["contacts"]), {"P_U1", "P_U13", "P_U20", "P_U22", "P_U23", "P_U101"})
        self.assertGreater(report["rear_ground_fill_delta_mm2"], 0)
        for row in report["contacts"].values():
            self.assertTrue(row["via_centers_mm"])
            self.assertGreater(row["via_connected_mm2"], 0)
            self.assertLessEqual(row["via_connected_mm2"], row["filled_mm2"])
            self.assertLessEqual(row["filled_mm2"], row["projected_mm2"])

    def test_mounts(self):
        check = read(POWER, "mounts")
        self.assertFalse(check["mechanical_fit_qualified"])
        count = 0
        for name, board, holes in [("power", POWER, 23), ("signal", SIGNAL, 12)]:
            result = check["boards"][name]
            self.assertEqual(result["source_pcb_sha256"], pcb_digest(board))
            self.assertEqual(result["drill_only_npth"], holes)
            self.assertEqual(result["hits"], [])
            self.assertAlmostEqual(result["washer_outer_max_mm"] / 2 + result["registration_max_mm"], 2.4)
            for gap in result["minimum_conservative_gap_mm"].values():
                self.assertGreater(gap["gap"], 0)
                count += 1
        self.assertEqual(count, 22)

    def test_housing_capture_is_stale(self):
        record = read(POWER, "mechanical-freshness")
        self.assertFalse(record["geometry_fresh"])
        self.assertEqual(record["errors"], [])
        for name, folder in [("power", POWER), ("signal", SIGNAL)]:
            path = record["selected_pcbs"][name]
            self.assertEqual(record["source_sha256"][path], pcb_digest(folder))
            self.assertTrue(any(d["field"] == "pose" for d in record["boards"][name]["differences"]))

    def test_receiving_boxes(self):
        report = read(POWER, "envelopes")
        self.assertEqual(report["freshness_key"], read(POWER, "mechanical-freshness")["freshness_key"])
        self.assertFalse(report["installed_fit_verified"])
        self.assertFalse(report["inherited_heights_approved"])
        self.assertEqual(report["moved"], dict(power=336, power_flipped=178, signal=33, signal_flipped=11))
        self.assertEqual(len(report["component_envelopes"]), 1552)
        self.assertEqual(len(report["tail_envelopes"]), 517)
        self.assertEqual(len(report["courtyard_check"]), 3)
        for entry in report["courtyard_check"]:
            self.assertGreater(entry["courtyard_gap_mm"], 0)

    def test_codec_reservation(self):
        report = read(SIGNAL, "ground")
        self.assertEqual(report["candidate"]["sha256"], pcb_digest(SIGNAL))
        self.assertEqual(report["candidate"]["body_crossings"], [])
        self.assertTrue(report["candidate"]["back_covers_body"])
        self.assertTrue(report["candidate"]["centered_body_covered"])
        self.assertEqual(report["A_U201"], {"assigned": 41, "no_connect": 8, "nets": 30, "placed": False})


if __name__ == "__main__":
    unittest.main()
