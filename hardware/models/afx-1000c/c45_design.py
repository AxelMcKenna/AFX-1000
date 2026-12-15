"""C45 power board for the fixed-input C44 insert. No copper changes."""

import c40_design as original

BASE = original.BASE
ROOT = BASE / "c45"
POWER = ROOT / "power"
VALUES = {ref: (value, note.replace("C40", "C45")) for ref, (value, note) in original.VALUES.items()}
VALUES.update(
    R41=("12.6k 0.1%", "C45 upper divider. Use W.R22 lot. Verify 0.2% total error."),
    R42=("8.45k 0.1%", "C45 lower divider. Use A.R51 lot. Verify 0.2% total error."),
)


def contract():
    parts = original.contract()
    for p in parts:
        if p["ref"] in VALUES:
            p["part"], p["note"] = VALUES[p["ref"]]
    return parts


def pcb():
    return original.pcb("C45", VALUES)


if __name__ == "__main__":
    original.generate_board(
        POWER,
        "C45",
        "C44",
        pcb(),
        contract(),
        "C44 ONLY / 95 mA RUN / R40 365k / R41 12.6k / R42 8.45k / C38 EFFECTIVE 90-110 nF",
    )
