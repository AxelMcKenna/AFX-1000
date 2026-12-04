"""Check physical pad groups on native boards that omit pad UUIDs."""

import importlib.util
from pathlib import Path
import tempfile
import unittest


def write_board(path, destination=None, bridge=True):
    # Both U1 lands deliberately share a number and omit UUIDs in the native file.
    def footprint(reference, x, y, offsets):
        pads = " ".join(
            f'(pad "1" smd rect (at {dx} 0) (size 1 1) (layers "F.Cu") (net 1 "SUPPLY"))'
            for dx in offsets
        )
        return f'(footprint "test" (layer "F.Cu") (at {x} {y}) (property "Reference" "{reference}" (at 0 0) (layer "F.SilkS")) {pads})'

    def segment(x, y):
        return f'(segment (start 12 10) (end {x} {y}) (width 0.25) (layer "F.Cu") (net 1))'

    path.write_text(
        '(kicad_pcb (version 20241229) (generator pcbnew) '
        '(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (37 "F.SilkS" user)) '
        '(net 0 "") (net 1 "SUPPLY") '
        + footprint("U1", 10, 10, [0, 2])
        + footprint("J1", 14, 10, [0])
        + footprint("J2", 12, 14, [0])
        + (segment(10, 10) if bridge else "")
        + (segment(*destination) if destination else "")
        + ")"
    )


@unittest.skipUnless(importlib.util.find_spec("pcbnew"), "KiCad Python bindings required")
class PhysicalPadJoinTests(unittest.TestCase):
    def test_duplicate_numbers_and_wrong_group(self):
        from hardware.fabrication.verify_power_pad_joins import verify

        with tempfile.TemporaryDirectory() as tmp:
            parent, candidate = (Path(tmp) / f"{name}.kicad_pcb" for name in ("parent", "candidate"))
            write_board(parent)
            write_board(candidate, (14, 10))
            joins = [("U1:1", "J1:1")]
            result = verify(parent, candidate, joins)
            self.assertEqual(result["native_opens"], result["baseline_opens"] - 1)
            self.assertTrue(result["saved_refill_reproduced"])
            write_board(candidate, (12, 14))
            with self.assertRaisesRegex(ValueError, "unexpected open count or physical pad group"):
                verify(parent, candidate, joins)
            write_board(parent, bridge=False)
            with self.assertRaisesRegex(ValueError, "U1:1 resolves to 2 connected groups"):
                verify(parent, candidate, joins)
