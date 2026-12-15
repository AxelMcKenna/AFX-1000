"""Verify every prior land and both shunt taps against the C33 power board."""

import json
import sys
import tempfile
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit
from c19_assembly import board
from c22_inspect import service
from c35_design import OLD, POWER, ROOT


def run(out, save):
    data = audit(POWER / "power", (0, 58), 2, out)
    pcb = k.LoadBoard(str(POWER / "power.kicad_pcb"))
    fp = {f.GetReference(): f for f in pcb.GetFootprints()}
    data["service_placements"] = service(fp, out, save, ROOT, 100)
    prefix, body = (ROOT.parent / "c34/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    candidate = board("c35/power/power", 94, 58)
    new = set(candidate["parts"]) - set(boards[1]["parts"])
    assert new == set("R39 R40 R41 R42 U16 U17 C36 C37 C38".split())
    for ref, expected in {
        "U16": "INA190A4IDCKR",
        "U17": "TLV9021DCKR",
        "R39": "0.039R 0.5%",
        "R40": "100k 1%",
        "R41": "2.43k 0.1%",
        "R42": "100k 1%",
        "C38": "100nF X7R 25V",
    }.items():
        assert fp[ref].GetValue() == expected
    original = k.LoadBoard(str(OLD / "power.kicad_pcb"))

    def pins(b):
        return {
            (f.GetReference(), pad.GetNumber()): (
                k.ToMM(pad.GetPosition()),
                k.ToMM(pad.GetSize()),
                pad.GetNetname(),
            )
            for f in b.GetFootprints()
            for pad in f.Pads()
            if pad.GetNumber()
        }

    prior, now = pins(original), pins(pcb)
    assert {key for key in prior if prior[key] != now[key]} == {("U15", "6"), ("C35", "1")}
    for key in prior:
        assert prior[key][:2] == now[key][:2]
    for ref in (*sorted(new), "U15", "C35"):
        boards[1]["parts"][ref] = candidate["parts"][ref]
    for ref, nets in dict(
        U16="GND GND PROTECTED LIMITED5 INSERT5 I_MON",
        U17="BAD_N GND I_TRIP I_AVG PROTECTED",
        R39="LIMITED5 INSERT5",
        R40="I_MON I_AVG",
        R41="REF25 I_TRIP",
        R42="I_TRIP GND",
        C36="PROTECTED GND",
        C37="PROTECTED GND",
        C38="I_AVG GND",
        J3="INSERT5 GND",
        C35="LIMITED5 GND",
        R24="INSERT5 UV_IN",
    ).items():
        for i, name in enumerate(nets.split(), 1):
            assert now[ref, str(i)][2] == "/" + name
    assert now["U15", "6"][2] == "/LIMITED5" and now["U8", "4"][2] == "/BAD_N"
    for i, x in enumerate([44.985, 47.015], 1):
        assert now["R39", str(i)][:2] == ((x, 41.2), (1.27, 1.93))
    for name in ["BAD_N", "REF25", "I_AVG", "I_MON", "I_TRIP", "OV_IN", "UV_IN", "LIMITED5", "INSERT5"]:
        tracks = [t for t in pcb.GetTracks() if t.GetNetname() == "/" + name]
        data[name + "_mm"] = round(
            sum(k.ToMM(t.GetLength()) for t in tracks if not isinstance(t, k.PCB_VIA)), 4
        )
        assert tracks
    assert data["I_AVG_mm"] < 5 and data["I_TRIP_mm"] < 5
    assert boards[1] == candidate
    from c11.inspect_pcb import rows

    for row in rows(ROOT / "service.csv"):
        part = boards[1]["parts"][row["ref"]]
        part["mode"] = "Factory"
        if row["process"] != "SMT":
            part["note"] = row["process"] + ". " + part["note"]
    assert sum(p["mode"] == "Owner" for p in boards[1]["parts"].values()) == 7
    prefix = (
        prefix.replace("C33 power", "C35 power")
        .replace("C34 assembly map", "C35 assembly map")
        .replace("C34 &nbsp; ·", "C35 &nbsp; ·")
    )
    page = (
        prefix
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )
    if save:
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "assembly.html").read_text() == page
    print(json.dumps(data))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        save = sys.argv[1:] == ["--save"]
        run(Path(tmp if save else sys.argv[1]), save)
