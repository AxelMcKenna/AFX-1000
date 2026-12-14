"""Reproducible local fit experiments, never produce order files or alter master designs."""

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import pcbnew as k
from screen import BOARDS, MODEL, hole_clearance


def run(dest, name, source):
    board = Path(source).name
    work = dest / board
    shutil.copytree((MODEL / source).parent, work)
    file = work / (board + ".kicad_pcb")
    b = k.LoadBoard(str(file))
    changed = set()
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            if name == "P" and ref in ["S30", "S31", "S33"] and not pad.GetNumber():
                pad.SetDrillSize(k.VECTOR2I_MM(1.1, 2.0))
                pad.SetSize(k.VECTOR2I_MM(1.1, 2.0))
            elif name == "P" and ref.startswith("P") and pad.GetNumber().startswith("MP"):
                pad.SetDrillSize(k.VECTOR2I_MM(3.6, 1.8))
            elif name == "A" and ref == "K1":
                pad.SetDrillSize(k.VECTOR2I_MM(1, 1))
                pad.SetSize(k.VECTOR2I_MM(1.5, 1.5))
            elif name == "W" and ref == "F1":
                pad.SetSize(k.VECTOR2I_MM(1.14, 2.03))
                pad.SetX(k.FromMM(22 + (-1 if pad.GetNumber() == "1" else 1) * 1.335))
            else:
                continue
            changed.add(ref)
    k.ZONE_FILLER(b).Fill(b.Zones())
    k.SaveBoard(str(file), b)
    result = work / "trial.json"
    subprocess.run(
        [
            "kicad-cli",
            "pcb",
            "drc",
            file,
            "--format",
            "json",
            "--schematic-parity",
            "--all-track-errors",
            "-o",
            result,
        ],
        check=True,
        timeout=150,
        stdout=subprocess.DEVNULL,
    )
    report = json.loads(result.read_text())
    warnings = report["violations"]
    assert all(v["type"] == "lib_footprint_mismatch" and v["severity"] == "warning" for v in warnings), (
        warnings
    )
    assert {v["items"][0]["description"].split()[-1] for v in warnings} == changed
    assert not report["unconnected_items"] and not report["schematic_parity"]
    gap = hole_clearance(
        {f.GetReference(): f for f in b.GetFootprints()},
        [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)],
    )
    return dict(drc_errors=0, library_mismatch=sorted(changed), pth_to_other_track_mm=gap)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps({name: run(Path(tmp), name, src) for name, src in BOARDS.items()}, indent=2))
