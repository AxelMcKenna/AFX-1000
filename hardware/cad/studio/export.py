"""Tessellate nominal installed parts from the repository's assembly registry."""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CAD = ROOT / "hardware/cad"
REG = CAD / "assembly_workflow/verification/main-fasteners-r2/registry.json"
SKIP = {"base_main_pcbs", "base_component_allocations", "cooling_installed"}
FIRST = [
    "controls_lid",
    "cooling_shell",
    "controls_knobs",
    "controls_keycaps",
    "base_rear_panel",
    "controls_guide",
]


def export(item):
    ref = item["id"]
    src = ROOT / item["source"]
    out = work / (ref + ".stl")
    script = work / (ref + ".scad")
    script.write_text(f"use <{src}>\n{item['module']}();\n")
    log = work / (ref + ".log")
    with log.open("w") as f:
        code = subprocess.call(
            ["openscad", "--export-format", "binstl", "-o", str(out), str(script)], stdout=f, stderr=f
        )
    if code or not out.is_file() or out.stat().st_size < 84:
        raise RuntimeError(f"Export failed for {ref}. See {log}")
    print(ref, log, flush=True)


if __name__ == "__main__":
    work = Path(sys.argv[1]).resolve()
    work.mkdir(parents=True, exist_ok=True)
    parts = json.loads(REG.read_text())["components"]
    parts = [
        p
        for p in parts
        if p["id"] not in SKIP and (p.get("scene", p["role"] == "installed") or p["id"] == "cooling_fans")
    ]
    parts.sort(key=lambda p: FIRST.index(p["id"]) if p["id"] in FIRST else len(FIRST))
    with ThreadPoolExecutor(max_workers=4) as workers:
        list(workers.map(export, parts))
    (work / "channel-map.csv").write_bytes(
        (ROOT / "hardware/electronics/led_driver/generated/channel-map.csv").read_bytes()
    )
    housing = CAD / "two_board_print_01"
    for part in ("shell", "lid", "rear_plate"):
        (work / f"r6_{part}.stl").write_bytes((housing / f"generated/r6/{part}/{part}.stl").read_bytes())
    (work / "captured.scad").write_bytes((housing / "captured.scad").read_bytes())
    for part, module in [
        ("bracket", "bracket_world"),
        ("arm", "translate([0,0,7.6])lever_arm"),
        ("guard", "guard"),
        ("shims", "shims_world"),
        ("shaft", "shaft"),
        ("heads", "screw_heads"),
    ]:
        export(
            dict(
                id="r5_" + part,
                source="hardware/cad/a11/mechanisms.scad"
                if part == "arm"
                else "hardware/cad/two_board_print_03/retention_r5.scad",
                module=module,
            )
        )
    # External cooling frames. The scene draws screen wires separately.
    src = CAD / "two_board_installation_06/r9/cooling_candidate.scad"
    script = work / "frame.scad"
    script.write_text(
        f"use <{src}>\n"
        + "for(y=[45,145]) { tbh09_pod(y); tbh09_guard(y); tbh09_exhaust_screen_frame(y); }\n"
        + "tbh09_hardware();tbh09_exhaust_hardware();\n"
    )
    subprocess.run(
        ["openscad", "--export-format", "binstl", "-o", str(work / "frame.stl"), str(script)], check=True
    )
