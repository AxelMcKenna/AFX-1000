"""Physical checks with KiCad 9 system Python."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.audit.screen import fit, hole_clearance
from c11.inspect_pcb import audit, rows
from c12_design import BOARDS, ROOT

mm = k.ToMM


def inspect(name, out):
    source, folder = BOARDS[name]
    path = ROOT / folder / name
    report = audit(path, *{"panel": ((4, 153), 2), "insert": ((0, 0), 4), "power": ((0, 58), 2)}[name], out)
    b = k.LoadBoard(str(path.with_suffix(".kicad_pcb")))
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    report["min_plated_hole_to_other_trace_mm"] = hole_clearance(
        fp, [t for t in b.GetTracks() if not isinstance(t, k.PCB_VIA)]
    )

    def pin(ref, n):
        return fp[ref].FindPadByNumber(str(n))

    def net(ref, n):
        return pin(ref, n).GetNetname().lstrip("/")

    old = k.LoadBoard(str(ROOT.parent / source / (name + ".kicad_pcb")))
    for f in old.GetFootprints():
        r = f.GetReference()
        assert (
            mm(f.GetPosition()) == mm(fp[r].GetPosition())
            and f.GetOrientationDegrees() == fp[r].GetOrientationDegrees()
        ), r
    if name == "panel":
        assert net("S33", 2) == "GND" and net("S33", 3).startswith("unconnected")
        assert net("S33", 1) == net("U5", 12) == net("U14", 3) == "K30"
        assert net("S33", 4) == net("U5", 11) == net("U14", 4) == "K31"
        assert net("U14", 5) == net("U14", 6) == "+3V3"
        levels = [[int(net("S33", throw) != s) for s in ["K30", "K31"]] for throw in [1, 3, 4]]
        assert levels == [[0, 1], [1, 1], [1, 0]]
        report["selector_K30_K31"] = levels
        assert net("U15", 6) == net("U15", 4) == "GND"
        assert sorted(int(p.GetNumber()) for p in fp["U15"].Pads()) == list(range(1, 21))
        for n in range(8):
            assert net("U15", 8 + n) == net(f"E{n + 1}", 1) == f"E{n}"
        for file in ("positions", "assembly-bom"):
            assert rows(path.parent / (file + "-owner.csv")) == [
                r for r in rows(path.parent / (file + ".csv")) if r["Designator"] != "U16"
            ]
        assert len(rows(path.parent / "positions-owner.csv")) == 162
        slots = [p for f in fp.values() for p in f.Pads() if p.GetDrillSize().x != p.GetDrillSize().y]
        assert len(slots) == 26
        assert (
            sum(mm(p.GetDrillSize()) == (1.1, 2) and p.GetAttribute() == k.PAD_ATTRIB_NPTH for p in slots)
            == 6
        )
        assert (
            sum(
                mm(p.GetDrillSize()) == (3.6, 1.8)
                and mm(p.GetSize()) == (4.1, 3)
                and p.GetAttribute() == k.PAD_ATTRIB_PTH
                for p in slots
            )
            == 20
        )
        assert (ROOT / "mechanical/legends.svg").read_text().count('width="13.6" height="20"') == 3
        assert "box(13.6,20,6)" in (ROOT / "mechanical/chassis.scad").read_text()
    elif name == "insert":
        assert [mm(p.GetDrillSize()) for p in fp["K1"].Pads()] == [(1, 1)] * 8
        assert [mm(p.GetSize()) for p in fp["K1"].Pads()] == [(1.5, 1.5)] * 8
        assert [net("K1", i) for i in (4, 6, 13, 11)] == ["OUT_L", "IN_L", "OUT_R", "IN_R"]
    else:
        assert all(mm(p.GetSize()) == (1.14, 2.03) for p in fp["F1"].Pads())
        assert abs(mm(pin("F1", 2).GetX() - pin("F1", 1).GetX()) - 2.67) < 0.00001
        assert fp["F1"].GetValue() == "046602.5NRHF"
        assert fp["U1"].GetValue() == "TPS259474LRPWR"
        assert [net("U1", i) for i in (1, 2, 4, 5, 6, 7, 8, 9)] == [
            "ON",
            "GND",
            "GND",
            "PROTECTED",
            "STAR5",
            "DVDT",
            "GND",
            "MAIN_ILM",
        ]
        assert all(net("U1", i).startswith("unconnected") for i in (3, 10))
        assert [net("D1", i) for i in (1, 2)] == ["STAR5", "GND"]
        assert [net("R15", i) for i in (1, 2)] == ["MAIN_ILM", "GND"]
        assert [net("C3", i) for i in (1, 2)] == ["DVDT", "GND"]
    # Except for S33, all existing panel / audio nets, pad centres and pin numbers stay fixed.
    if name != "power":

        def pads(board):
            return sorted(
                (f.GetReference(), p.GetNumber(), mm(p.GetPosition()), p.GetNetname())
                for f in board.GetFootprints()
                for p in f.Pads()
                if p.GetNumber()
                and not (
                    name == "panel"
                    and (f.GetReference(), p.GetNumber()) in [("U15", "21"), ("S33", "1"), ("S33", "2")]
                )
            )

        assert pads(old) == pads(b)
    return report


if __name__ == "__main__":
    results = {name: inspect(name, Path(sys.argv[1])) for name in BOARDS}
    boards = {
        key: k.LoadBoard(str(ROOT / folder / (name + ".kicad_pcb")))
        for key, (name, (_, folder)) in zip("PAW", BOARDS.items(), strict=True)
    }
    results["clearances"] = fit(boards)
    print(json.dumps(results, indent=2))
    panel = k.LoadBoard(str(ROOT / "controller/panel.kicad_pcb"))
    sensor = panel.FindFootprintByReference("U16")
    for pad in sensor.Pads():
        layers = pad.GetLayerSet()
        assert layers.Contains(k.F_Paste)
        layers.RemoveLayer(k.F_Paste)
        pad.SetLayerSet(layers)
    k.SaveBoard(str(Path(sys.argv[1]) / "owner.kicad_pcb"), panel)
