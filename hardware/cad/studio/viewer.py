"""Assemble an offline lighting demonstrator and CAD gallery."""

import base64
import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

from lighting import SEGMENTS, check_wiring, example

HERE = Path(__file__).resolve().parent
NAMES = [
    "panel",
    "lights",
    "complete",
    "exploded",
    "installed",
    "ports",
    "cad-front",
    "cad-rear",
    "cad-open",
    "cad-lever",
    "codec-mounted",
    "codec-lands",
    "codec-back",
]


def build(work, assets, out, wiring=HERE.parent / "two_board_controls_04"):
    panel = work / "mesh"
    keys = json.loads(
        next(s for s in (panel / "captured.scad").read_text().splitlines() if s.startswith("buttons = "))
        .split(" = ")[1]
        .rstrip(";")
    )
    mapping = panel / "channel-map.csv"
    sample = example(mapping)
    with mapping.open() as f:
        channels = check_wiring(list(csv.DictReader(f)), wiring)
    channels.sort(key=lambda c: int(c["Logical_channel"]))
    leds = [key for key in keys if key[0] in sample]
    assert len(leds) == 25
    pins = json.loads((HERE / "codec-pins.json").read_text())
    codec = HERE.parent / "ess9292_routing/signal/signal_main.kicad_pcb"
    if pins["sha256"] != sha256(codec.read_bytes()).hexdigest():
        raise ValueError("Update the ESS renders for the changed layout")
    pins["nets"] = json.loads((HERE.parent / "ess9292_trial/review.json").read_text())["schematic_pins"]
    if set(pins["nets"]) != set(pins["polygons"]):
        raise ValueError("Check A_U201 pin projection")
    package = dict(keys=leds, channels=channels, example=sample, segments=SEGMENTS, pins=pins)
    page = (
        (HERE / "viewer.template.html")
        .read_text()
        .replace("/*CONFIG*/", json.dumps(package, separators=(",", ":")).replace("<", r"\u003c"))
    )
    for name in NAMES:
        jpeg = (assets / f"afx1000-{name}.jpg").read_bytes()
        if name.startswith("codec-") and pins["sha256"].encode() not in jpeg[:1024]:
            raise ValueError(f"Re-render {name} for the trial PCB")
        page = page.replace(f"{{{{{name}}}}}", "data:image/jpeg;base64," + base64.b64encode(jpeg).decode())
    assert "{{" not in page
    out.write_text(page)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
