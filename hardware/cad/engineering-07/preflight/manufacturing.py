"""Run the native and plotted fabrication checks against the exact restored T4."""
# ruff: noqa: E402

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
T4 = HERE.parent / "cooling/t4"
sys.path[:0] = [str(T4), str(HERE.parent / "qualification")]
import production
import project


def audit(work):
    expected = json.loads((T4 / "inspection.json").read_text())["board_sha256"]
    src = work / "restored"
    project.build(src, restore=True)
    out = work / "inspection"
    result = production.run("power", src / project.board.PCB, out, expected_sha256=expected)
    project.verify_erc(json.loads((out / "electrical.json").read_text()))
    (HERE / "t4.json").write_text(json.dumps(dict(board_sha256=expected, **result), indent=2) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Require assertions")
    if len(sys.argv) > 1:
        audit(Path(sys.argv[1]).resolve())
    else:
        with TemporaryDirectory() as tmp:
            audit(Path(tmp))
