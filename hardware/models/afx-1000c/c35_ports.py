"""C35 power-board extraction and supervision terminals."""

import hashlib
import json
import subprocess
from pathlib import Path

from c22_ports import NETS as prior

ROOT = Path(__file__).resolve().parent
BOARDS = {"W": "c35/power/power"}
NETS = dict(prior)
NETS["W.GND"] += " U5.2 U6.2 U7.2 R20.2 R21.2 U2.2"
NETS["W.STAR5"] += " U5.5 U6.5 U7.6 R19.1 R14.1 R9.1"
NETS["W.GND"] += " U8.7 U9.4 U10.1 U11.3 U12.3 U13.2 U14.1 R23.2 R25.2"
NETS["W.PROTECTED"] += " U8.14 U9.8 U10.4 U11.5 U12.5 U13.5 SW1.1"
NETS["W.REG5"] = "U4.1 U15.1 R17.1 R22.1"
NETS["W.INSERT5"] = "R39.2 J3.1 R24.1 U16.5"
NETS["W.GND"] += " U15.2 U16.2 U17.2 R42.2"
NETS["W.PROTECTED"] += " U16.3 U17.5"
NETS["W.LIMITED5"] = "U15.6 R39.1 U16.4"


def extract(revision="c35"):
    pcb = ROOT / revision / "power/power.kicad_pcb"
    fingerprint = hashlib.sha256(pcb.read_bytes()).hexdigest()
    data = {}
    for key in NETS:
        print(key, flush=True)
        data[key[2:]] = [
            json.loads(
                subprocess.check_output(
                    ["/usr/bin/python3", ROOT / "c21_mesh.py", "--" + revision, key, str(pitch)]
                )
            )
            for pitch in ((8, 10) if key == "W.GND" else (20, 22))
        ]
    assert fingerprint == hashlib.sha256(pcb.read_bytes()).hexdigest()
    (ROOT / revision / "copper.json").write_text(
        json.dumps(dict(nets=data, sha256=fingerprint), indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    extract()
