"""Include the local D28 driver in the C32 distribution model."""

import hashlib
import json
import subprocess

import c31_dc
import c32_rail as previous
from c34_design import BASE, ROOT

BOARDS = previous.BOARDS | {"A": "c34/audio/insert"}
NETS = previous.NETS | {"A.+3V3": previous.NETS["A.+3V3"] + " U38.5"}


def fingerprint():
    return {
        k: hashlib.sha256((BASE / (path + ".kicad_pcb")).read_bytes()).hexdigest()
        for k, path in BOARDS.items()
    }


def extract():
    digest = fingerprint()
    data = {
        key: [
            json.loads(
                subprocess.check_output(["/usr/bin/python3", BASE / "c21_mesh.py", "--logic34", key, str(p)])
            )
            for p in (20, 22)
        ]
        for key in NETS
    }
    assert fingerprint() == digest
    return dict(sha=digest, data=data)


def check(mesh=False):
    return previous.check(mesh, root=ROOT, ports=NETS, calculate=extract, identify=fingerprint)


if __name__ == "__main__":
    for name, db in [("copper", c31_dc.extract(ROOT)), ("rail", extract())]:
        (ROOT / (name + ".json")).write_text(json.dumps(db, indent=2, sort_keys=True) + "\n")
    print(check())
