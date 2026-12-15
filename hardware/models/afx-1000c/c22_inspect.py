"""KiCad 9 checks for the C22 power assembly."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit, rows
from c19_assembly import board
from c22_design import OLD, ROOT


def routing_geometry(track):
    """Compare both annular lands and the drill on these two-layer through vias."""
    if isinstance(track, k.PCB_VIA):
        return (
            "via",
            k.ToMM(track.GetPosition()),
            track.GetWidth(k.F_Cu),
            track.GetWidth(k.B_Cu),
            track.GetDrillValue(),
        )
    return track.GetLayer(), k.ToMM(track.GetStart()), k.ToMM(track.GetEnd()), track.GetWidth()


def service(fp, out, save, root, count):
    from c17_design import write

    owner = {"A1", "C7", "C8", "J3", "J4", "J24", "SW1"}
    top = {r for r, f in fp.items() if any(p.IsOnLayer(k.F_Paste) for p in f.Pads())}
    bom = {r["Reference"]: r for r in rows(root / "power/bom.csv")}
    assert len(top) == count and top == set(bom) - owner
    assert {r for r in top if any(p.GetDrillSize().x for p in fp[r].Pads())} == {"J1"}
    assert sum(p.GetDrillSize().x > 0 for p in fp["J1"].Pads()) == 4
    service_rows = []
    for position in rows(out / "power-orientation.csv"):
        r = position["ref"]
        if r not in top:
            continue
        assert position["side"] == "F.Cu" and position["marked_pad"]
        process = {
            "J1": "SMT + solder 4 shell tabs. Verify origin",
            "U1": "Inspect hidden joints",
            "U4": "Inspect hidden joints",
            "C11": "Verify effective capacitance",
        }.get(r, "SMT")
        if "U8" in fp and r in {"C14","C15","C16","C23","C24","C34",*(f"C{i}" for i in range(25,31))}:
            process = "Check effective capacitance"
        if "U17" in fp:
            process = {"R39":"Screen assembled shunt transfer", "U16":"Check 1DS and gain 200", "U17":"Verify open drain 1OT", "C38":"Check effective capacitance"}.get(r,process)
        service_rows.append(
            dict(
                process=process,
                **position,
                **{key: bom[r][key] for key in ("Part_or_value", "Footprint", "Source", "Note")},
            )
        )
    path = root / "service.csv"
    if save:
        write(path, service_rows)
    assert rows(path) == service_rows and len(service_rows) == len(top)
    return len(service_rows)


def inspect(out, save=False, *, root=ROOT, changes=None, service_count=43, rewired=None, replaced=()):
    power = root / "power"
    changes = changes or {}
    report = audit(power / "power", (0, 58), 2, out)
    b = k.LoadBoard(str(power / "power.kicad_pcb"))
    old = k.LoadBoard(str(OLD / "power.kicad_pcb"))
    fp = {f.GetReference(): f for f in b.GetFootprints()}

    report["service_placements"] = service(fp, out, save, root, service_count)

    def pads(f):
        return sorted(
            (
                p.GetNumber(),
                k.ToMM(p.GetPosition()),
                k.ToMM(p.GetSize()),
                k.ToMM(p.GetDrillSize()),
                p.GetNetname()
                if (f.GetReference(), p.GetNumber()) not in ({("J3", "1")} | (rewired or set()))
                else None,
            )
            for p in f.Pads()
        )

    for f in old.GetFootprints():
        r = f.GetReference()
        if r in replaced:
            continue
        assert pads(f) == pads(fp[r]) and f.GetLayer() == fp[r].GetLayer(), r
        if r != "J4":
            assert changes.get(r, f.GetValue()) == fp[r].GetValue()

    def pin(r, n):
        return fp[r].FindPadByNumber(str(n))

    def net(r, n):
        return pin(r, n).GetNetname().removeprefix("/")

    assert [net("U4", n) for n in range(1, 12)] == [
        "REG5",
        "SW_B",
        "GND",
        "SW_A",
        "STAR5",
        "REG_EN" if "U8" in fp else "VANA",
        "VANA",
        "VANA",
        "GND",
        "FB5",
        "GND",
    ]
    for j in range(1, 11):
        assert k.ToMM(pin("U4", j).GetSize()) == (0.6, 0.24)
    assert k.ToMM(pin("U4", 11).GetSize()) == (1.65, 2.4)
    assert k.ToMM(pin("U4", 1).GetPosition()) == (61.6, 38)
    assert k.ToMM(pin("L1", 1).GetPosition()) == (58.15, 37.15)
    assert k.ToMM(pin("L1", 1).GetSize()) == (1.5, 2.5)
    assert [net("L1", i) for i in [1, 2]] == ["SW_B", "SW_A"]
    assert net("J3", 1) == ("INSERT5" if "U15" in fp else "REG5")
    assert net("U4", 1) == "REG5" and net("J4", 1) == net("J4", 3) == "STAR5"
    assert [net("R17", i) for i in [1, 2]] == [net("C18", i) for i in [1, 2]] == ["REG5", "FB5"]
    assert [net("R18", i) for i in [1, 2]] == ["FB5", "GND"]
    assert [net("R16", i) for i in [1, 2]] == ["STAR5", "VANA"]
    lengths = {}
    for n in ["SW_A", "SW_B", "FB5"]:
        tracks = [t for t in b.GetTracks() if t.GetNetname() == "/" + n]
        assert tracks and all(not isinstance(t, k.PCB_VIA) and t.GetLayer() == k.F_Cu for t in tracks)
        lengths[n] = round(sum(k.ToMM(t.GetLength()) for t in tracks), 3)
        assert lengths[n] < 8
    report["switch_and_feedback_routes_mm"] = lengths
    return report


def drawing(root=ROOT, power_count=50):
    revision = root.name.upper()
    boards = [
        board("c19/audio/insert", 100, 100),
        board(f"{root.name}/power/power", 94, 58),
        board("c21/controller/panel", 326, 149),
    ]
    assert [len(b["parts"]) for b in boards] == [134, power_count, 193]
    nets = {
        key: {ref: {p[0]: p[-1] for p in part["pads"]} for ref, part in b["parts"].items()}
        for key, b in zip("AWP", boards)
    }
    remap = {
        "D13": "HEARTBEAT",
        "D26": "DSP_READY",
        "D28": "RELAY_PERMISSION",
        "D14": "SEND",
        "REG5": "VIN5",
        "INSERT5": "VIN5",
        "LINE24": "VIN24",
    }
    for w in rows(root / "wires.csv"):
        a, r = w["from"].split(".")
        c, t = w["to"].split(".")
        n = w["signal"]
        assert nets[a][r][w["pin"]] == n
        assert nets[c][t][w["target_pin"]] == (
            "STAR5" if w["to"] == "W.J4" and n != "GND" else remap.get(n, n)
        )
    assert nets["W"]["J24"]["2"].startswith("unconnected")
    data = json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
    template = (
        (ROOT.parent / "c19_locator.html")
        .read_text()
        .replace("C19 assembly map", f"{revision} assembly map")
        .replace("C19 &nbsp; ·", f"{revision} &nbsp; ·")
        .replace("C12 controller", "C21 controller")
        .replace("C14 power", f"{revision} power")
    )
    return template.replace("/*BOARD_DATA*/null", data)


if __name__ == "__main__":
    if sys.argv[1:] == ["--draw"]:
        (ROOT / "assembly.html").write_text(drawing())
    elif sys.argv[1:] == ["--service"]:
        import tempfile

        with tempfile.TemporaryDirectory() as d:
            inspect(Path(d), True)
    else:
        print(json.dumps(inspect(Path(sys.argv[1]))))
        assert (ROOT / "assembly.html").read_text() == drawing()
