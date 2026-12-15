"""Compare C39 to C38 using KiCad 9 and build the offline locator."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c16_inspect import compare
from c19_assembly import board
from c19_inspect import parallels
from c38_inspect import relay_land_patterns
from c39_card import card

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c39"
OLD = BASE / "c38"


def check(out, save):
    changed = {"/" + n for n in "OP_L PAD_L OP_R A24 IN_R K2_RETURN K3_RETURN GAIN_LOW".split()}
    exceptions = {"K2", "K3", "R540", "R541"}
    result = compare(out, ROOT / "audio", OLD / "audio", changed, exceptions, set(), layers=2)
    b = k.LoadBoard(str(ROOT / "audio/insert.kicad_pcb"))
    prior = k.LoadBoard(str(OLD / "audio/insert.kicad_pcb"))
    relay_land_patterns(b, te=True)
    runs = parallels(b)
    assert {
        key.replace("K2_RETURN", "GAIN_LOW").replace("K3_RETURN", "GAIN_LOW"): v for key, v in runs.items()
    } == parallels(prior)
    result["near_parallel_mm"] = runs
    a = board("c39/audio/insert", 100, 100)
    prefix, body = (OLD / "assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    for ref in sorted(exceptions | {"K1"}):
        boards[0]["parts"][ref] = a["parts"][ref]
    assert boards[0] == a
    page = (
        prefix.replace("C38", "C39")
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )
    if save:
        (ROOT / "relays.svg").write_text(card(a["parts"]))
        (ROOT / "assembly.html").write_text(page)
    assert (ROOT / "assembly.html").read_text() == page
    assert (ROOT / "relays.svg").read_text() == card(a["parts"])
    return result


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1]), "--save" in sys.argv)))
