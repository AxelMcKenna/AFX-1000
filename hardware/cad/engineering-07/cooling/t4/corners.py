"""Re-solve the two weakest thin-copper cases on a finer grid using both native layouts."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from feed import ANALOG, ROOT, SITE, E, board, model, pcb


def run(project):
    feeds = json.loads((E / "feeds.json").read_text())
    design = json.loads((E / "qualification/construction.json").read_text())["power"]
    cases = [(0.05, 63, 63, wall) for wall in [35, 25]]

    def check(path):
        b = pcb.LoadBoard(str(path.resolve()))
        return dict(sha256=board.digest(path), rows=model(b, "analog", ANALOG, feeds, design, cases=cases))

    with TemporaryDirectory() as tmp:
        source = Path(tmp) / board.PCB
        source.write_text(board.layout())
        old = check(source)
    feeds["analog"]["transfer_vias_mm"].append(SITE)
    new = check(project / board.PCB)
    (ROOT / "corners.json").write_text(json.dumps(dict(T3=old, T4=new), indent=2) + "\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
