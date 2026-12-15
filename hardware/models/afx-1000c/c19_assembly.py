"""Offline component locator from the three matched KiCad 9 boards."""

import csv
import json
import sys
from pathlib import Path

import pcbnew as k

ROOT = Path(__file__).resolve().parent


def read(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def board(source, w, h):
    path = ROOT / source
    b = k.LoadBoard(str(path.with_suffix(".kicad_pcb")))
    frame = b.GetBoardEdgesBoundingBox()
    left, top = [v + 0.025 for v in k.ToMM(frame.GetOrigin())]
    assert (
        abs(k.ToMM(frame.GetWidth()) - w - 0.05) < 1e-5 and abs(k.ToMM(frame.GetHeight()) - h - 0.05) < 1e-5
    )
    bom = {r["Reference"]: r for r in read(path.parent / "bom.csv")}
    fit = {r["Designator"] for r in read(path.parent / "positions.csv")} if path.name == "panel" else set()
    parts = {}
    for f in b.GetFootprints():
        ref = f.GetReference()
        if ref.startswith("H"):
            continue
        row = bom.pop(ref)
        assert row["Part_or_value"] == f.GetValue()
        face = f.GetLayerName()
        assert face in ("F.Cu", "B.Cu")
        mode = "Factory" if ref in fit else "Electrode" if ref.startswith("E") else "Owner"
        fit.discard(ref)
        pads = []
        for p in f.Pads():
            if not p.GetNumber():
                continue
            x, y = k.ToMM(p.GetPosition())
            box = p.GetBoundingBox()
            pads.append(
                [
                    p.GetNumber(),
                    round(x - left, 5),
                    round(y - top, 5),
                    round(k.ToMM(box.GetWidth()), 5),
                    round(k.ToMM(box.GetHeight()), 5),
                    p.GetNetname().removeprefix("/"),
                ]
            )
        assert pads
        parts[ref] = dict(
            value=f.GetValue(),
            face=face,
            mode=mode,
            note=row["Note"],
            mark="A5" if path.name == "power" and ref == "J1" else "1",
            pads=sorted(pads),
        )
    assert not bom and not fit
    return dict(w=w, h=h, parts=dict(sorted(parts.items())))


def generate():
    boards = [
        board("c19/audio/insert", 100, 100),
        board("c14/power/power", 94, 58),
        board("c12/controller/panel", 326, 149),
    ]
    assert [len(b["parts"]) for b in boards] == [134, 38, 193]
    data = json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
    return (ROOT / "c19_locator.html").read_text().replace("/*BOARD_DATA*/null", data)


if __name__ == "__main__":
    output = ROOT / "c19/assembly.html"
    if sys.argv[1:] == ["--check"]:
        assert output.read_text() == generate()
    else:
        assert not sys.argv[1:]
        output.write_text(generate())
