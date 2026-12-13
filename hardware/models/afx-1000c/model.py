"""Bind C01 to exact S06 connector nets. Generate mechanical study and interface map."""

import csv
import json
from hashlib import sha256
from itertools import product

from design import HERE, HW, design

S06 = HW / "cad/engineering-06"
SIGNAL_SHA = "74efda65dee4993fdac3da90f87a4e046a9cdd63a427f27ecae873891e65f6ae"
PORTS = [
    ("J2", 1, "A_J701", 1, "P19_SRC", "A__P19", "guard", 25),
    ("J2", 2, "A_J701", 2, "AGND", "LINK_AGND", "return", None),
    ("J2", 3, "A_J701", 3, "N19_SRC", "A__N19", "guard", 25),
    ("J2", 4, "A_J701", 4, "P12_SRC", "A__P12", "guard", 150),
    ("J2", 5, "A_J701", 5, "N12_SRC", "A__N12", "guard", 150),
    ("J24", 1, "A_J701", 6, "V5_REG_SRC", "A__V5_REG", "guard", 251),
    ("J23", 1, "D_J1001", 1, "5V_DIG_SRC", "D__5V_DIG", "guard shared", 2400),
    ("J23", 1, "A_J702", 1, "5V_DIG_SRC", "A__5V_DIG", "guard shared", None),
    ("J20", 1, "D_J1001", 2, "AGND", "LINK_AGND", "return", None),
    ("J21", 1, "A_J702", 2, "AGND", "LINK_AGND", "return", None),
    ("J501", 1, "D_J1001", 1, "5V_DIG", "D__5V_DIG", "sense", None),
    ("J501", 2, "A_J402", 2, "V3V3_IO", "LINK_V3V3_IO", "logic", None),
    ("J501", 3, "A_J402", 1, "AGND", "LINK_AGND", "sense return", None),
    ("J503", 1, "A_J403", 1, "AGND", "LINK_AGND", "sense return", None),
    ("J503", 2, "A_J403", 2, "NBIAS_L", "/A_ADC/NBIAS_L", "sense", None),
    ("J503", 3, "A_J403", 3, "NBIAS_R", "/A_ADC/NBIAS_R", "sense", None),
    ("J504", 1, "A_J402", 7, "AGND", "LINK_AGND", "logic return", None),
    ("J504", 2, "A_J402", 8, "PRE_ANALOG_OK", "/A_CODEC/PRE_ANALOG_OK", "permission", None),
] + [
    ("J502", i, "A_J701", i, n, "A__" + n if n != "AGND" else "LINK_AGND", "sense", None)
    for i, n in enumerate(["P19", "AGND", "N19", "P12", "N12", "V5_REG"], 1)
]


def assembly():
    sig = json.loads((S06 / "pair.json").read_text())["signal"]
    assert sha256((S06 / "signal" / sig["file"]).read_bytes()).hexdigest() == sig["sha256"] == SIGNAL_SHA
    data = next(l for l in (S06 / "bench.html").read_text().splitlines() if l.startswith("const boards="))
    board = json.loads(data[13:-1])["signal"]
    assert board["sha"] == SIGNAL_SHA
    signal = {(r, p[0]): p[1] for r, c in board["parts"].items() for p in c["pins"] if p[0]}
    power = {(c["ref"], p["number"]): p["net"] for c in design() for p in c["pins"]}
    for a, b, c, d, src, dst, mode, current in PORTS:
        assert power[a, str(b)] == src and signal[c, str(d)] == dst, (a, b, c, d)
        if mode.startswith("guard"):
            assert src.endswith("_SRC") and dst.endswith(src[:-4])
    assert len({r[4] for r in PORTS if r[6].startswith("guard")}) == 6
    with (HERE / "interfaces.csv").open("w") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [["C01", "pin", "S06", "pin", "C01_net", "S06_net", "path", "allocation_mA"], *PORTS]
        )
    # Coordinate-only study. Keep all legacy signal XY positions, shift C01 by +16,+33.
    assert min(108 - y for x, y in sig["profile_mm"]) >= 3
    (HERE / "boards.scad").write_text(
        """// Board envelopes only. No electrical or chassis fit approval.
signal_outline = """
        + json.dumps(sig["profile_mm"])
        + """;
module afx1000c(explode=0) {
    color("#16585b") linear_extrude(1.6) polygon(signal_outline);
    color("#247960") translate([116,108,explode]) cube([160,70,1.6]);
    // Transparent protected distribution bay. Its circuits are still required.
    color([1,0.53,0.12,0.35]) translate([30,108,0]) cube([81,70,1.6]);
}
afx1000c();
"""
    )


def control_contract():
    # Required steady-state permission. This is deliberately separate from the
    # physical overvoltage disconnect and the E11 edge/timing qualification.
    count = 0
    for bits in product([False, True], repeat=8):
        for guard, codec, watchdog, ready, permit, manual in product([False, True], repeat=6):
            pre = all(bits)
            analogue = pre and codec
            input_relay = guard and analogue and watchdog
            processed = input_relay and ready and permit and not manual
            assert processed == all([*bits, guard, codec, watchdog, ready, permit, not manual])
            count += int(processed)
    assert count == 1


if __name__ == "__main__":
    assembly()
    control_contract()
