"""Audit C23 placements using the KiCad 9 Python interpreter."""

import json
import sys
import tempfile
from pathlib import Path

from c22_inspect import drawing, inspect
from c23_design import ROOT, materials


def run(out, save):
    values = materials()
    result = inspect(out, save, root=ROOT, changes=values)
    path = ROOT / "assembly.html"
    if save:
        path.write_text(drawing(ROOT))
    assert path.read_text() == drawing(ROOT)
    print(json.dumps(result))


if __name__ == "__main__":
    if sys.argv[1:] == ["--save"]:
        with tempfile.TemporaryDirectory() as d:
            run(Path(d), True)
    else:
        run(Path(sys.argv[1]), False)
