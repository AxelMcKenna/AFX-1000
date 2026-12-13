"""Assemble an offline lighting demonstrator and CAD gallery."""

import base64
import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

from lighting import SEGMENTS, check_wiring, example
from revisions import board_hashes, cooling_hash

HERE = Path(__file__).resolve().parent
BOARDS = {
    "signal": HERE.parent / "engineering-07/signal/signal_main.kicad_pcb",
    "power": HERE.parent / "p06_contact_trial/power/power_protection.kicad_pcb",
}
PCB_VIEWS = ["s07-p06-front", "s07-p06-back", "s07-detail", "p06-contact-detail"]
CHASSIS = {"complete", "exploded", "installed", "ports", "lights"}
TRIAL_VIEWS = {
    "s7r-t4-front": ("signal", "power"),
    "s7r-t4-back": ("signal", "power"),
    "s7r-clock": ("signal",),
    "s7r-dac": ("signal",),
    "t4-feed": ("power",),
}
NAMES = [
    *TRIAL_VIEWS,
    *PCB_VIEWS,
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
    hashes = {name: sha256(path.read_bytes()).hexdigest() for name, path in BOARDS.items()}
    if hashes != board_hashes():
        raise ValueError("Refresh the assembly review for the changed boards")
    if pins["sha256"] != hashes["signal"]:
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
    trial = {**board_hashes(True), "cooling": cooling_hash()}
    for name in NAMES:
        jpeg = (assets / f"afx1000-{name}.jpg").read_bytes()
        sources = trial if name in CHASSIS or name in TRIAL_VIEWS else hashes
        if name in CHASSIS:
            required = ("signal", "power", "cooling")
        elif name in TRIAL_VIEWS:
            required = TRIAL_VIEWS[name]
        elif name.startswith("codec-") or name == "s07-detail":
            required = ("signal",)
        elif name in PCB_VIEWS:
            required = ("signal", "power")
        else:
            required = ()
        for role in required:
            if sources[role].encode() not in jpeg[:1024]:
                raise ValueError(f"Re-render {name} for the current {role} source")
        page = page.replace(f"{{{{{name}}}}}", "data:image/jpeg;base64," + base64.b64encode(jpeg).decode())
    assert "{{" not in page
    out.write_text(page)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
