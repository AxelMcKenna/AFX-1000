"""Compare the power PCB against a constrained three-value and silk edit."""

import json
import sys
import tempfile
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit
from c19_assembly import board
from c22_inspect import service
from c33_design import POWER, ROOT, VALUES, layout


def run(out, save):
    assert (POWER / "power.kicad_pcb").read_text() == layout()
    data = audit(POWER / "power", (0, 58), 2, out)
    pcb = k.LoadBoard(str(POWER / "power.kicad_pcb"))
    fp = {f.GetReference(): f for f in pcb.GetFootprints()}
    data["service_placements"] = service(fp, out, save, ROOT, 91)
    prefix, body = (ROOT.parent / "c32/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    candidate = board("c33/power/power", 94, 58)
    for ref, value in VALUES.items():
        boards[1]["parts"][ref]["value"] = value
    assert boards[1] == candidate
    prefix = (
        prefix.replace("C29 power", "C33 power")
        .replace("C32 assembly map", "C33 assembly map")
        .replace("C32 &nbsp; ·", "C33 &nbsp; ·")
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
