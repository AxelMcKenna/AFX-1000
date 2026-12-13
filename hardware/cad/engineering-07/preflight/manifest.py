"""Identify the native design inputs and the review records generated against them."""

import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def inventory():
    paths = [
        p
        for name in ("signal", "cooling/power")
        for p in (ROOT / name).rglob("*")
        if p.suffix in (".kicad_pcb", ".kicad_sch", ".kicad_pro", ".kicad_dru", ".kicad_sym", ".kicad_mod")
        or p.name in ("sym-lib-table", "fp-lib-table")
    ]
    paths.extend(
        HERE / name
        for name in [
            "refill.json",
            "reload.json",
            "S7R.patch",
            "returns.json",
            "parts.csv",
            "pins.csv",
            "sourcing.csv",
            "access.json",
            "t4.json",
        ]
    )
    paths.extend(
        ROOT / "cooling/t4" / name
        for name in ["T4.patch.gz", "via-treatment.csv", "cad/shell.stl", "cad/kit.step"]
    )
    return {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


if __name__ == "__main__":
    (HERE / "manifest.json").write_text(json.dumps(inventory(), indent=2) + "\n")
