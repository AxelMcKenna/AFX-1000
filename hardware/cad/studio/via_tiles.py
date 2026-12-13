"""Prepare native, high resolution KiCad tiles centered on the three new trial vias."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import pcbnew as pcb
import shapely as sh
from codec_mesh import drill_shapes, plot, point, save_mesh
from revisions import ENGINEERING, board_hashes


def prepare(root):
    report = ENGINEERING / "preflight"
    sites = json.loads((report / "returns.json").read_text())["sites"]
    power = json.loads((ENGINEERING / "cooling/t4/inspection.json").read_text())
    for role, filename, side, targets in [
        (
            "signal",
            "S7R/signal_main.kicad_pcb",
            "F",
            {
                "s7r-clock": sites["D_J1005.2"]["via_mm"],
                "s7r-dac": sites["A__DAC_RN"]["via_mm"],
            },
        ),
        ("power", "T4/power_protection.kicad_pcb", "B", {"t4-feed": power["xy_mm"]}),
    ]:
        path = root / filename
        digest = board_hashes(True)[role]
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Restore the reviewed {role} project")
        board = pcb.LoadBoard(str(path))
        holes = drill_shapes(board)
        vias = {point(t.GetPosition()) for t in board.GetTracks() if isinstance(t, pcb.PCB_VIA)}
        for name, (x, y) in targets.items():
            if (x, y) not in vias:
                raise ValueError(f"Missing via at {x}, {y}")
            tile = sh.box(x - 16, y - 16, x + 16, y + 16)
            out = root / name
            out.mkdir(exist_ok=True)
            save_mesh(role, out, board, tile, [h for h in holes if h.intersects(tile)])
            plot(path, side, out, tile, 110, role)
            (out / f"{role}.json").write_text(json.dumps(dict(sha256=digest, center=[x, y])))
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Board changed during export")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]).resolve())
