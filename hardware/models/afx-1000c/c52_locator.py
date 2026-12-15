"""Read the staged boards with KiCad's system Python. Coordinates in mm."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c19_assembly import board
from c42_mounts import extract


def inspect(path, width, height):
    data = board(path, width, height)
    pcb = k.LoadBoard(str(path.with_suffix(".kicad_pcb")))
    x0, y0 = k.ToMM(pcb.GetDesignSettings().GetAuxOrigin())
    for ref, item in data["parts"].items():
        fp = pcb.FindFootprintByReference(ref)
        x, y = k.ToMM(fp.GetPosition())
        item["origin"] = [round(x - x0, 5), round(y0 - y, 5)]
        item["angle"] = fp.GetOrientationDegrees()
        item["footprint"] = str(fp.GetFPID().GetLibItemName())
    return data


if __name__ == "__main__":
    root = Path(sys.argv[1])
    mounts = {
        key: extract(root / (name + ".kicad_pcb"), x, y, strict=True)
        for key, name, x, y in [
            ("A", "audio/insert", 222, 33),
            ("W", "power/power", 12, 2.7),
            ("P", "controller/panel", 0, 0),
        ]
    }
    (root / "holes.json").write_text(json.dumps(mounts, indent=2) + "\n")
    print(
        json.dumps(
            dict(
                A=inspect(root / "audio/insert", 100, 100),
                W=inspect(root / "power/power", 94, 58),
                P=inspect(root / "controller/panel", 326, 149),
            )
        )
    )
