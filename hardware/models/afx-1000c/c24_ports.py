"""C24 power-board extraction and comparator sense terminals."""

import hashlib
import json
import subprocess
from pathlib import Path

from c22_ports import NETS as prior

ROOT = Path(__file__).resolve().parent
BOARDS = {"W": "c24/power/power"}
NETS = dict(prior)
NETS["W.GND"] += " U5.2 R20.2 U2.2"
NETS["W.STAR5"] += " U5.5 R19.1 C11.1"


def extract():
    pcb = ROOT / "c24/power/power.kicad_pcb"
    fingerprint = hashlib.sha256(pcb.read_bytes()).hexdigest()
    data = {}
    for key in NETS:
        print(key, flush=True)
        data[key[2:]] = [
            json.loads(
                subprocess.check_output(["/usr/bin/python3", ROOT / "c21_mesh.py", "--c24", key, str(pitch)])
            )
            for pitch in ((8, 10) if key == "W.GND" else (20, 22))
        ]
    assert fingerprint == hashlib.sha256(pcb.read_bytes()).hexdigest()
    (ROOT / "c24/copper.json").write_text(
        json.dumps(dict(nets=data, sha256=fingerprint), indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    extract()
