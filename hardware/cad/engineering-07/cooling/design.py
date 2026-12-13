"""S07/P06 removable heat sink. Absolute installed coordinates, mm, Z up."""

import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAD = HERE.parents[1]
PLATE = (22, 12, 316, 184)
THICK, FIN_H, FIN_W, PITCH = 3.5, 18, 0.50, 6
FLOOR, PCB = 2.8, 7.9
BOND, CERAMIC, GEL = 0.05, 7.70, 0.15
INSET, REGISTRATION, SPREAD = 0.15, 0.20, 0.10
WINDOW = 0.80
CLAMPS = [
    (30, 20),
    (149, 20),
    (224, 20),
    (307, 20),
    (30, 123),
    (149, 107),
    (205, 107),
    (308, 139),
    (50, 137),
    (149, 175),
    (205, 175),
    (303, 175),
]
FEET = [(x, y) for x in (65, 277) for y in (24, 172)]
ACCESS_R = 4.25
TAP_R = 1.25


def read(path):
    return json.loads(path.read_text())


def layout(mesh):
    data = read(HERE.parent / "assembly.json")
    receiving = read(HERE.parent / "qualification/receiving.json")
    for name, path in [
        ("power", CAD / "p06_contact_trial/power/power_protection.kicad_pcb"),
        ("signal", HERE.parent / "signal/signal_main.kicad_pcb"),
    ]:
        if data["boards"][name] != sha256(path.read_bytes()).hexdigest():
            raise ValueError(f"Refresh {name} installation")
    assert receiving["sha256"] == data["boards"]["power"]
    ledger = read(CAD.parent / "electronics/power_distribution/p03/generated/heatmap.json")
    watts = {
        "P_" + r["ref"]: r["conservative_loss_allocation_w"]
        for r in ledger["thermal_regions"]
        if "conservative_loss_allocation_w" in r
    }
    assert abs(sum(watts.values()) - ledger["total_conservative_loss_allocation_w"]) < 1e-6
    contacts = {}
    for name, r in receiving["thermal"].items():
        option = r["bore_clear_option"]
        a, b, c, d = option["bounds_mm"]
        contacts[name] = dict(
            center=[(a + c) / 2, (b + d) / 2],
            size=[round(c - a - 2 * INSET, 3), round(d - b - 2 * INSET, 3)],
            bore_gap_min=option["bore_clearance_mm"],
            watts=watts.pop(name),
        )
    # Only available with the verified flat, capped pair. No open or tented hole under gel.
    patch = read(HERE / "copper.json")
    assert patch["parent"] == data["boards"]["power"]
    site = contacts["P_U20"]
    site.pop("bore_gap_min")
    site.update(center=patch["center"], size=patch["size"], capped=patch["capped"])
    assert set(watts) == {"P_U10", "P_Q101"}
    assert abs(BOND + CERAMIC + GEL - PCB) < 1e-8 and REGISTRATION + SPREAD - INSET <= 0.150001
    lines = (mesh / "captured.scad").read_text().splitlines()

    def parse(key):
        return json.loads(next(l.split(" = ")[1].rstrip(";") for l in lines if l.startswith(key + " = ")))

    assert all(z == PCB for ref, x, y, z, d in parse("mounts") if ref.startswith("H_NEW"))
    # Also relieve both lever bracket nut pockets inside the plate boundary.
    holes = [(306, 69), (306, 102)]
    holes.extend(
        (x, y) for _, x, y, *_ in parse("mounts") if PLATE[0] < x < PLATE[2] and PLATE[1] < y < PLATE[3]
    )
    holes.extend((x, y) for x, y, z in parse("touch_mounts"))
    # Mill interruptions across each affected rib for tools and feet. No thin remnants.
    ribs = []
    for n in range(49):
        x = 25 + PITCH * n
        spans = [(13, 183)]
        for cx, cy, r in (
            [(x, y, 5.5) for x, y in holes]
            + [(x, y, 10.5) for x, y in FEET]
            + [(x, y, 2.5) for x, y in CLAMPS]
        ):
            if abs(cx - x) > r + FIN_W / 2:
                continue
            spans = [
                (l, h) for a, b in spans for l, h in [(a, min(b, cy - r)), (max(a, cy + r), b)] if h - l >= 5
            ]
        ribs.extend((x, l, h) for l, h in spans)
    return dict(
        boards=data["boards"],
        power_derivative_sha256=patch["candidate"],
        contacts=contacts,
        unlanded_W=watts,
        access=holes,
        ribs=ribs,
        clamps=CLAMPS,
        feet=FEET,
    )


# Ground monolithic AlN, bottom to top. Intermediate shoulders stop below rear parts.
def sections(name, tip):
    levels = {"P_U20": [(6.0, 6.0, 4.2), (5.0, 3.6, 6.2)], "P_U101": [(3.4, 3.2, 4.2)]}
    return levels.get(name, []) + [(*tip, PCB - GEL)]


def centered(name):
    return 0.0, 0.0
