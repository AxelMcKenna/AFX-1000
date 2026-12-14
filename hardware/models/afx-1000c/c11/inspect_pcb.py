"""Read layout masters with KiCad 9. Positions, pin-1 witnesses and paste exclusions."""

import csv
import json
import sys
from pathlib import Path

import pcbnew as k

ROOT = Path(__file__).resolve().parent
MODEL = ROOT.parent


def rows(f):
    with f.open() as s:
        return list(csv.DictReader(s))


def audit(path, origin, layers, out):
    b = k.LoadBoard(str(path.with_suffix(".kicad_pcb")))
    assert k.ToMM(b.GetDesignSettings().GetAuxOrigin()) == origin
    assert b.GetCopperLayerCount() == layers
    vias = [t for t in b.GetTracks() if isinstance(t, k.PCB_VIA)]
    fp = {f.GetReference(): f for f in b.GetFootprints()}

    def xy(item):
        x, y = k.ToMM(item.GetPosition())
        return round(x - origin[0], 5), round(origin[1] - y, 5)

    report = []
    for ref, f in sorted(fp.items()):
        if ref.startswith("H"):
            continue
        for pad in f.Pads():
            if pad.GetAttribute() != k.PAD_ATTRIB_SMD or not pad.GetNumber():
                continue
            box = pad.GetBoundingBox()
            for via in vias:
                x, y = via.GetPosition()
                dx = max(box.GetLeft() - x, 0, x - box.GetRight())
                dy = max(box.GetTop() - y, 0, y - box.GetBottom())
                assert dx * dx + dy * dy >= 300000**2, (path, ref, pad.GetNumber(), xy(via))
        first = f.FindPadByNumber("A5" if ref == "J1" and path.name == "power" else "1")
        report.append(
            (
                ref,
                f.GetValue(),
                f.GetLayerName(),
                *xy(f),
                f.GetOrientationDegrees() % 360,
                first.GetNumber() if first else "",
                *(xy(first) if first else ("", "")),
            )
        )
    if path.name == "power":
        for i, (x, y) in enumerate([(4, 4), (90, 4), (4, 54), (90, 54)], 1):
            assert xy(fp["H" + str(i)]) == (x, 58 - y)
        assert xy(fp["J1"]) == (23.5, 54.6)
        assert xy(fp["SW1"].FindPadByNumber("2")) == (51.5, 53)
        assert [xy(fp["A1"].FindPadByNumber(str(n))) for n in (1, 2, 3)] == [
            (80, 40),
            (80, 37.46),
            (80, 34.92),
        ]
    if path.name == "panel":
        cpl = rows(path.parent / "positions.csv")
        bom = [ref for r in rows(path.parent / "assembly-bom.csv") for ref in r["Designator"].split(",")]
        assert len(set(bom)) == len(cpl) == 163 and sorted(bom) == sorted(r["Designator"] for r in cpl)
        for r in cpl:
            f = fp[r["Designator"]]
            assert xy(f) == (float(r["Mid X"][:-2]), float(r["Mid Y"][:-2]))
            assert f.GetLayer() == k.F_Cu and f.GetOrientationDegrees() % 360 == float(r["Rotation"])
        for i in range(1, 9):
            ref = f"E{i}"
            assert ref not in bom
            pad = fp[ref].FindPadByNumber("1")
            assert pad.IsOnLayer(k.F_Cu) and not pad.IsOnLayer(k.F_Paste) and not pad.IsOnLayer(k.F_Mask)
    if out:
        with (out / (path.name + "-orientation.csv")).open("w") as s:
            w = csv.writer(s, lineterminator="\n")
            w.writerow("ref,value,side,origin_x,origin_y,rotation,marked_pad,pad_x,pad_y".split(","))
            w.writerows(report)
    return dict(layers=layers, via_count=len(vias), aux_origin_mm=origin, placements=len(report))


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    result = {}
    for path, origin, layers in [
        (ROOT / "power/power", (0, 58), 2),
        (MODEL / "c08/audio/insert", (0, 0), 4),
        (MODEL / "c10/controller/panel", (4, 153), 2),
    ]:
        result[path.name] = audit(path, origin, layers, out)
    print(json.dumps(result, indent=2))
