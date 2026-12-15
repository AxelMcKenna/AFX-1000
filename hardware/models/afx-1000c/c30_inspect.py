"""Use KiCad to compare all tracks and pads with C19 and refresh the locator."""

import json
import sys
from pathlib import Path

from c16_inspect import compare
from c19_assembly import board
from c30_build import AUDIO, MASTER, NEW, NOTE, OLD, PREV, ROOT


def locator():
    s = (PREV / "assembly.html").read_text()
    prefix, body = s.split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    a = board("c30/audio/insert", 100, 100)
    u = boards[0]["parts"]["U35"]
    assert u["value"] == OLD
    u.update(value=NEW, note=NOTE)
    assert boards[0] == a
    prefix = (
        prefix.replace("C29 assembly map", "C30 assembly map")
        .replace("C29 &nbsp; ·", "C30 &nbsp; ·")
        .replace("C19 audio insert", "C30 audio insert")
    )
    return (
        prefix
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )


if __name__ == "__main__":
    target = ROOT / "assembly.html"
    html = locator()
    if sys.argv[1] == "--save":
        target.write_text(html)
    else:
        assert html == target.read_text()
        print(json.dumps(compare(Path(sys.argv[1]), AUDIO, MASTER, set(), set(), set(), layers=2)))
