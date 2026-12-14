"""C12 net contracts. Keep C08, C10 and C11 sources and layout masters frozen."""

from copy import deepcopy
from pathlib import Path

import c08
import c10_controller
import c11_power

from hardware.electronics.common.flat_schematic import generate

ROOT = Path(__file__).resolve().parent / "c12"
BOARDS = {
    "panel": ("c10/controller", "controller"),
    "insert": ("c08/audio", "audio"),
    "power": ("c11/power", "power"),
}
EFUSE = "https://www.ti.com/lit/ds/symlink/tps25947.pdf"
FUSE = "https://datasheet.lcsc.com/datasheet/pdf/f9d1e619648bc30dba3bcfa2e5e44d0c.pdf"


def contract(name):
    old = {"panel": c10_controller.build, "insert": c08.audio, "power": c11_power.build}
    p = {item["ref"]: item for item in old[name]()}
    if name == "panel":
        for part in p.values():
            part["footprint"] = part["footprint"].replace("RMX_C10:", "RMX_C12:")
        switch = p["S33"]
        switch["pins"][0]["net"] = "K30"
        switch["pins"][1]["net"] = "GND"
        switch.update(
            note="Verify pin 2 common and 2-1, 2-3, 2-4 on sample before order.",
            source="https://datasheet.lcsc.com/datasheet/pdf/39fcef34462917ff9922c33e708581d0.pdf",
        )
        touch = p["U15"]
        assert touch["pins"].pop()["number"] == "21"
        for i, q in enumerate(touch["pins"]):
            q["side"] = "L" if i < 10 else "R"
        touch.update(
            footprint="RMX_C12:MPR121_2059",
            source="https://www.nxp.com/docs/en/package-information/98ASA00021D.pdf",
            note="20 perimeter contacts. No central paste or exposed pad.",
        )
    elif name == "insert":
        p["J_BP2"]["part"] = "Seed D13 D26 D28 D14 3V3D GND"
        p["K1"].update(
            footprint="RMX_C12:G5V-2_1mm",
            source="https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf",
        )
    else:
        p["F1"].update(
            part="046602.5NRHF",
            footprint="RMX_C12:Littelfuse_466",
            source=FUSE,
            note="Secondary protection. Do not credit with opening at 3 A.",
        )
        p["U1"].update(
            part="TPS259474LRPWR",
            source=EFUSE,
            footprint="RMX_C12:RPW0010A",
            note="Latch-off circuit breaker. Fixed 5.1 V source only. No OVLO. ITIMER open.",
        )

        def assign(ref, names, nets):
            p[ref]["pins"] = [
                dict(
                    number=str(i + 1), name=n, net=v, kind="passive", side="L" if i < len(nets) // 2 else "R"
                )
                for i, (n, v) in enumerate(zip(names.split(), nets, strict=True))
            ]

        assign(
            "U1",
            "EN OVLO PG PGTH IN OUT DVDT GND ILM ITIMER",
            ["ON", "GND", None, "GND", "PROTECTED", "STAR5", "DVDT", "GND", "MAIN_ILM", None],
        )
        p["C3"]["pins"][0]["net"] = "DVDT"
        p["C3"]["part"] = "8.2n 50V C0G 5%"
        p["R15"] = deepcopy(p["R5"])
        p["R15"].update(
            ref="R15",
            part="1.43k 0.1%",
            x=157.48,
            y=447.04,
            note="U1 only. 2.33 A nominal. Qualify at temperature.",
        )
        assign("R15", "1 2", ["MAIN_ILM", "GND"])
        p["D1"] = deepcopy(p["R15"])
        p["D1"].update(
            ref="D1",
            part="B340A-13-F",
            footprint="Diode_SMD:D_SMA",
            x=259.08,
            note="Negative excursion clamp. Stripe to output.",
        )
        assign("D1", "K A", ["STAR5", "GND"])
        for ref in ("R6", "R7"):
            p[ref].update(
                part="10R 1% 1.5W HP",
                source="https://www.vishay.com/docs/20043/crcwhpe3.pdf",
                note="CRCW251210R0FKEGHP. Qualify pulse train on real copper.",
            )
        p["R10"]["part"] = "150k 1%"
        p["C11"]["part"] = "2.2u 16V X7R"
        p["J4"]["note"] = "Straight to panel J4"
    return list(p.values())


def schematic(name):
    dest = ROOT / BOARDS[name][1]
    dest.mkdir(parents=True, exist_ok=True)
    size, flags, legend = {
        "panel": (
            (1550, 2050),
            [(v, 76.2 + i * 152.4, 2019.3) for i, v in enumerate(["GND", "+3V3", "+5V"])],
            "A1 AND JST ON BACK",
        ),
        "insert": (
            (1020, 1570),
            [(v, 76.2 + 127 * i, 1524) for i, v in enumerate(["GND", "+5V", "+3V3", "A24"])],
            "J24 BOOST ONLY / ISOLATED RCA",
        ),
        "power": ((520, 497), [], "SEALED 5.1 V ONLY / U1 LATCH-OFF / J24 OUTPUT"),
    }[name]
    generate(
        dest,
        "C12" + {"panel": "P", "power": "W", "insert": "A"}[name],
        name,
        contract(name),
        [(20.32, 17.78, f"AFX-1000C C12 / {name.upper()} / {legend} / REVIEW ONLY")],
        page=size,
        flags=flags,
    )
    for f in (dest / "fp-lib-table", dest / "bom.csv"):
        f.write_text(f.read_text().replace("KICAD10_", "KICAD9_"))


if __name__ == "__main__":
    for name in BOARDS:
        schematic(name)
