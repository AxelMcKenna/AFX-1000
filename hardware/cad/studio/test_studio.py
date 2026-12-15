"""Validate the offline preview against the design sources without Blender."""

import csv
import json
import os
import tempfile
import unittest
from pathlib import Path

from driver_pads import drawing
from lighting import check_wiring, example
from viewer import HERE, NAMES, TRIAL_VIEWS, build

ROOT = HERE.parents[2]
IMAGES = ROOT / "docs/assets/hardware"
PANEL = Path(os.environ.get("AFX_PANEL_SOURCES", HERE.parent / "two_board_controls_04"))
MAP = Path(
    os.environ.get("AFX_CHANNEL_MAP", ROOT / "hardware/electronics/led_driver/generated/channel-map.csv")
)
CAPTURE = Path(os.environ.get("AFX_CONTROL_CAPTURE", HERE.parent / "two_board_print_01/captured.scad"))


class Panel(unittest.TestCase):
    def test_indicator_population(self):
        states = example(MAP)
        self.assertEqual(len(states), 96)
        self.assertEqual(sum(bool(v) for v in states.values()), 53)
        self.assertEqual([k for k in states if k.startswith("ring_")], ["ring_r", "ring_g", "ring_b"])
        self.assertEqual(sum(k.startswith("meter_") for k in states), 40)
        self.assertEqual(sum(k.startswith("digit_") for k in states), 24)
        self.assertEqual(sum(k.startswith("bank_") for k in states), 4)
        keys = json.loads(
            next(t for t in CAPTURE.read_text().splitlines() if t.startswith("buttons = "))
            .split(" = ")[1]
            .rstrip(";")
        )
        self.assertEqual(
            {k[0] for k in keys if k[0] not in states}, {"tap", "nudge_up", "nudge_down", "bank"}
        )

    def test_hardware(self):
        with MAP.open() as f:
            rows = check_wiring(list(csv.DictReader(f)), PANEL)
        self.assertEqual(len(set((r["Header"], r["Pin"]) for r in rows)), 96)
        self.assertEqual(len(set((r["IC"], r["OUT"]) for r in rows)), 96)
        self.assertEqual({r["IC"] for r in rows}, {f"D_U300{i}" for i in range(1, 5)})

    def test_wrong_outputs_fail(self):
        for key in ("Function", "Pin", "DAP_pin"):
            with MAP.open() as f:
                rows = list(csv.DictReader(f))
            rows[0][key] = rows[1][key]
            with self.assertRaises(ValueError):
                check_wiring(rows, PANEL)

    def test_exposed_pads(self):
        from xml.etree import ElementTree

        svg = drawing()
        self.assertEqual((HERE / "driver-pads.svg").read_text(), svg)
        root = ElementTree.fromstring(svg)
        self.assertEqual(len(root.findall(".//{*}circle")), 21)

    def test_codec(self):
        from hashlib import sha256

        path = HERE.parent / "engineering-07/signal/signal_main.kicad_pcb"
        digest = sha256(path.read_bytes()).hexdigest()
        info = json.loads((HERE / "codec-review.json").read_text())
        self.assertEqual(info["signal_sha256"], digest)
        self.assertEqual(len(info["ground_vias_under_body"]), 9)
        self.assertEqual(info["other_vias_under_body"], 0)
        rows = [r for r in info["nearby"] if "full_ground_layers" in r]
        self.assertEqual(len(rows), 26)
        audit = json.loads((HERE.parent / "engineering-07/audit.json").read_text())
        self.assertEqual(info, audit["planes"])
        self.assertTrue(all(r["full_ground_layers"] for r in rows))
        projections = json.loads((HERE / "codec-pins.json").read_text())
        self.assertEqual(projections["sha256"], digest)
        self.assertEqual(set(projections["polygons"]), {str(i) for i in range(1, 50)})
        for quad in projections["polygons"].values():
            self.assertEqual(len(quad), 4)
            self.assertTrue(all(0 < x < 1000 and 0 < y < 720 for x, y in quad))

    def test_gallery(self):
        with tempfile.TemporaryDirectory() as folder:
            tmp = Path(folder)
            inputs = tmp / "mesh"
            inputs.mkdir()
            (inputs / "captured.scad").write_bytes(CAPTURE.read_bytes())
            (inputs / "channel-map.csv").write_bytes(MAP.read_bytes())
            out = tmp / "viewer.html"
            build(tmp, IMAGES, out, PANEL)
            self.assertEqual(out.read_bytes(), (HERE / "viewer.html").read_bytes())
            self.assertEqual(out.read_text().count("data:image/jpeg;base64,"), len(NAMES))

            # Reject the archived S06 image even if it has the candidate filename.
            old = IMAGES / "afx1000-s06-p06-front.jpg"
            (tmp / "afx1000-s07-p06-front.jpg").write_bytes(old.read_bytes())
            # A baseline board must also fail if someone relabels it as the newer trial.
            (tmp / "afx1000-s7r-t4-front.jpg").write_bytes(
                (IMAGES / "afx1000-s07-p06-front.jpg").read_bytes()
            )
            with self.assertRaisesRegex(ValueError, "Re-render s7r-t4-front"):
                build(tmp, tmp, out, PANEL)
            for name in TRIAL_VIEWS:
                path = f"afx1000-{name}.jpg"
                (tmp / path).write_bytes((IMAGES / path).read_bytes())
            with self.assertRaisesRegex(ValueError, "Re-render s07-p06-front"):
                build(tmp, tmp, out, PANEL)

    def test_chassis_sources(self):
        from revisions import board_hashes, cooling_hash
        from viewer import CHASSIS

        expected = {**board_hashes(True), "cooling": cooling_hash()}
        for view in CHASSIS:
            header = (IMAGES / f"afx1000-{view}.jpg").read_bytes()[:1024]
            for role, digest in expected.items():
                self.assertIn(f"{role}={digest}".encode(), header, view)

    def test_documents(self):
        original = (ROOT / "AFX-1000.md").read_text()
        engineering = (HERE.parent / "engineering-07/README.md").read_text()
        revisions = (ROOT / "hardware/REVISIONS.md").read_text()
        trials = (HERE.parent / "engineering-07/preflight/README.md").read_text()
        for view in NAMES:
            path = f"docs/assets/hardware/afx1000-{view}.jpg"
            if view.startswith("cad-"):
                self.assertIn(path, revisions)
            elif view in {"s7r-clock", "s7r-dac"}:
                self.assertIn(path, trials)
            elif view in {
                "s07-p06-front",
                "s07-p06-back",
                "p06-contact-detail",
                "s07-detail",
                "codec-lands",
                "codec-back",
            }:
                self.assertIn(path, engineering)
            elif view != "panel":
                self.assertIn(path, original)
            jpg = (IMAGES / f"afx1000-{view}.jpg").read_bytes()
            self.assertTrue(jpg.startswith(b"\xff\xd8") and jpg.endswith(b"\xff\xd9"))
            self.assertIn(b"Blender:", jpg[:1024])


if __name__ == "__main__":
    unittest.main()
