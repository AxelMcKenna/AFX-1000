"""Source identities shared by the KiCad extractor, Blender and the gallery."""

import json
from hashlib import sha256
from pathlib import Path

ENGINEERING = Path(__file__).resolve().parents[1] / "engineering-07"
T4 = ENGINEERING / "cooling/t4/cad"


def board_hashes(trials=False):
    if not trials:
        return json.loads((ENGINEERING / "assembly.json").read_text())["boards"]
    return {
        "signal": json.loads((ENGINEERING / "preflight/returns.json").read_text())["trial"],
        "power": json.loads((ENGINEERING / "preflight/t4.json").read_text())["board_sha256"],
    }


def cooling_hash():
    return sha256(
        b"".join((T4 / name).read_bytes() for name in ("layout.json", "shell.stl", "kit.step"))
    ).hexdigest()
