"""C47B stereo insert. Two independent 164 ohm series strings in parallel."""

import shutil
import subprocess
from copy import deepcopy

import c46_design as old

from hardware.electronics.common.flat_schematic import generate

BASE = old.BASE
ROOT = BASE / "c47"
AUDIO = ROOT / "audio"
PCB_REVISION = "C47B"
PRIOR_REVISION = "C46-M1"
DROP = set()
INSERT_LANDS = (125, 329)
STRINGS = (
    ("R541", "R543", "BALLAST_A"),
    ("R544", "R545", "BALLAST_B"),
)
REFS = tuple(ref for first, second, _ in STRINGS for ref in (first, second))


def contract():
    parts = old.contract()
    source = next(p for p in parts if p["ref"] == "R541")
    parts.remove(source)
    for p in parts:
        if p["source"] == "See c46/orders.csv":
            p["source"] = "See c47/orders.csv"
        if p["ref"] == "K1":
            p["note"] = f"H1 winding only. {PCB_REVISION} with C45B S2."
        if p["ref"] in ("J_IN1", "J_IN2", "J_OUT1", "J_OUT2"):
            net = p["pins"][0]["net"]
            p["note"] = f"Rear RCA. Tip to 1 ({net}), sleeve to 2 (GND). Insulate both."
        if p["ref"] == "K3":
            p["note"] = "IM21GR 3 V. Pin 1 positive. Two 164 ohm strings in parallel on pin 8."
    for i, ref in enumerate(REFS):
        a, b, mid = STRINGS[i // 2]
        pins = ("K3_RETURN", mid) if ref == a else (mid, "GAIN_LOW")
        r = deepcopy(source)
        r.update(ref=ref, x=355.6 + 139.7 * i, note=f"CRCW120682R0FKEAHP only. Fit both {a} and {b}.")
        for pad, n in zip(r["pins"], pins, strict=True):
            pad["net"] = n
        parts.append(r)
    return parts


def build():
    AUDIO.mkdir(exist_ok=True, parents=True)
    shutil.copy(old.AUDIO / "insert.kicad_pro", AUDIO)
    shutil.copytree(old.AUDIO / "RMX_C13.pretty", AUDIO / "RMX_C13.pretty", dirs_exist_ok=True)
    generate(
        AUDIO,
        "C47A",
        "insert",
        contract(),
        [
            (20.32, 17.78, "AFX-1000C C47B / DUAL SUPPLY MONITOR / ENGINEERING HOLD"),
            (20.32, 25.4, "C45B S2 POWER / C21 PANEL / C44 FIRMWARE ONLY / H1 BYPASS"),
            (20.32, 32.0, "K3 IM21GR ONLY / MAIN NC / SEND NO / CHECK BOTH POLES"),
            (20.32, 38.1, "U32 SENSES FUSED5 / U26 SENSES +5V / ENTRY AND LOCAL BLEEDS REQUIRED"),
            (
                165.1,
                1651.0,
                "Q2 LOW SIDE / D2 CLAMP / (R541 + R543) IN PARALLEL WITH (R544 + R545) / FIT ALL FOUR",
            ),
            (723.9, 1574.8, "U39 / LTAEN / PIN 1 IN / STAT OPEN / CTL LOW"),
        ],
        page=(1020, 2090),
        flags=[
            (v, 76.2 + 127 * i, 2032.0) for i, v in enumerate(["GND", "FUSED5", "+3V3", "A24", "TIMER_VDD"])
        ],
    )
    f = AUDIO / "fp-lib-table"
    f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))
    subprocess.run(["/usr/bin/python3", BASE / "c47_route.py"], cwd=BASE, check=True)


if __name__ == "__main__":
    build()
