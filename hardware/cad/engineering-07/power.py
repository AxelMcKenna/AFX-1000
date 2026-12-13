"""Solve both local feeds on the power contact candidate using the S06 models."""

from pathlib import Path
import json
from tempfile import TemporaryDirectory
import sys

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
sys.path[:0] = [str(CAD / "engineering-06"), str(CAD / "power_completion")]
import analog_stack
import check_local_feed

power = CAD / "p06_contact_trial/power"
if __name__ == "__main__":
    # Stage the S06 transfer coordinates next to the candidate in isolation.
    with TemporaryDirectory() as tmp:
        analog_stack.HERE = Path(tmp)
        folder = Path(tmp) / "power"
        folder.mkdir()
        for path in [power / "power_protection.kicad_pcb", CAD / "engineering-06/power/supply-layout.json"]:
            (folder / path.name).symlink_to(path)
        analog = analog_stack.measure()
    digital = check_local_feed.measure(power, HERE)
    assert analog["board_sha256"] == digital["board_sha256"]
    (HERE / "feeds.json").write_text(json.dumps(dict(analog=analog, digital=digital), indent=2) + "\n")
