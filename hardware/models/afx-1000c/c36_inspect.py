"""Check the unchanged C35 layout and regenerate the shop list and interactive locator."""

import json
import sys
import tempfile
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit
from c19_assembly import board
from c22_inspect import service
from c36_design import POWER, ROOT, VALUES
from c36_design import pcb as expected_pcb


def run(out, save):
    data = audit(POWER / "power", (0, 58), 2, out)
    pcb = k.LoadBoard(str(POWER / "power.kicad_pcb"))
    fp = {f.GetReference(): f for f in pcb.GetFootprints()}
    data["service_placements"] = service(fp, out, save, ROOT, 100)
    prefix, body = (ROOT.parent / "c35/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    candidate = board("c36/power/power", 94, 58)
    assert (POWER / "power.kicad_pcb").read_text() == expected_pcb()
    for ref, (value, _) in VALUES.items():
        assert fp[ref].GetValue() == value
    assert set(candidate["parts"]) == set(boards[1]["parts"])
    boards[1] = candidate
    from c11.inspect_pcb import rows

    for row in rows(ROOT / "service.csv"):
        part = boards[1]["parts"][row["ref"]]
        part["mode"] = "Factory"
        if row["process"] != "SMT":
            part["note"] = row["process"] + ". " + part["note"]
    assert sum(p["mode"] == "Owner" for p in boards[1]["parts"].values()) == 7
    prefix = prefix.replace("C35", "C36")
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
