"""Use the same 85 C local-feed boundaries and mesh as the construction study."""

import json
import sys
from pathlib import Path

from project import ROOT, SITE, board

E = ROOT.parents[1]
sys.path.insert(0, str(E / "qualification"))
from construction import ANALOG, model, pcb  # noqa: E402


def evaluate(path):
    b = pcb.LoadBoard(str(path.resolve()))
    feeds = json.loads((E / "feeds.json").read_text())
    baseline = json.loads((E / "qualification/construction.json").read_text())
    feeds["analog"]["transfer_vias_mm"].append(SITE)
    rows = model(b, "analog", ANALOG, feeds, baseline["power"])
    result = {"board_sha256": board.digest(path), "terminals": feeds["analog"]["terminals"], "analog": rows}
    for prior, new in zip(baseline["analog"], rows, strict=True):
        for key in ("pitch_mm", "wall_um", "outer_um", "inner_um", "transfer_depth_mm"):
            assert prior[key] == new[key]
        assert new["milliohms_85C"] < prior["milliohms_85C"]
        assert new["peak_via_fraction"] < prior["peak_via_fraction"]
    (ROOT / "feed.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    evaluate(Path(sys.argv[1]) / board.PCB)
