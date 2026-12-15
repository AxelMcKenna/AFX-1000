"""Audit the W board and combine its placements with the unchanged C39 and C21."""

import json
import sys
from pathlib import Path

import c40_design as d
import pcbnew as k
from c11.inspect_pcb import audit, rows
from c19_assembly import board
from c22_inspect import service
from c36_inspect import radial_fit


def check(out, save, d=d, insert="c39", previous="C37D", revision="C40"):
    path = d.POWER / "power.kicad_pcb"
    assert path.read_text() == d.pcb()
    data = audit(d.POWER / "power", (0, 58), 2, out)
    pcb = k.LoadBoard(str(path))
    fp = {f.GetReference(): f for f in pcb.GetFootprints()}
    data["service_placements"] = service(fp, out, save, d.ROOT, 100)
    prefix, body = (d.BASE / insert / "assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    note = boards[0]["parts"]["K1"]["note"]
    assert note.count(previous + " S2") == 1
    boards[0]["parts"]["K1"]["note"] = note.replace(previous + " S2", revision + " S2")
    fresh = board(revision.lower() + "/power/power", 94, 58)
    for ref, part in fresh["parts"].items():
        old = boards[1]["parts"][ref]
        assert part["pads"] == old["pads"] and part["face"] == old["face"]
        if ref in d.VALUES:
            assert part["value"] == d.VALUES[ref][0]
            old.update(value=part["value"], note=part["note"])
        else:
            assert old["value"] == part["value"]
    for r in rows(d.ROOT / "service.csv"):
        part = boards[1]["parts"][r["ref"]]
        assert part["mode"] == "Factory"
        if r["ref"] in d.VALUES and r["process"] != "SMT":
            part["note"] = r["process"] + ". " + part["note"]
    data["radial_fit"] = radial_fit(fp, boards)
    prefix = (
        prefix.replace(previous + " S2", revision + " S2")
        .replace(" + " + previous + " ", " + " + revision + " ")
        .replace("C39 assembly map", "C39 + C40 assembly map")
        .replace("C39 &nbsp;", "C39 + C40 &nbsp;")
    )
    page = (
        prefix
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )
    if save:
        (d.ROOT / "assembly.html").write_text(page)
    assert (d.ROOT / "assembly.html").read_text() == page
    return data


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]), "--save" in sys.argv)))
