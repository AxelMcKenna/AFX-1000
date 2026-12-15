"""Add the C53 regulator enable network to the C52 Home board using KiCad 9."""

import csv
import json
import shutil
from copy import deepcopy
from pathlib import Path

import pcbnew as k
from c46_power import pt

from hardware.electronics.common.flat_schematic import generate

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "c52/power"
GATE = BASE / "c52/startup/gate"
ROOT = BASE / "c53"

ADD = {
    "U18": (
        "U17",
        64,
        52.25,
        180,
        "Open drain. Pin 1 to REG_EN by U11, pin 3 to START_SENSE, pin 4 to REF25.",
    ),
    "C39": ("C37", 62.1, 54.7, 180, "U18 local supply bypass."),
    "R43": (
        "R10",
        69.2875,
        50.55,
        180,
        "Select 128.05 to 130.00k including tolerance, drift and uncertainty. Use R10 lot.",
    ),
    "R44": ("R41", 65.775, 49.95, 180, "Use A.R68 lot. Check 0.2% including drift."),
    "R45": ("R41", 68.0, 52.6, 180, "Positive feedback. Use A.R53 lot. Check 0.2% including drift."),
    "R46": ("R41", 65.775, 54.6, 0, "EN load to ground. Use A.R53 lot. Check 0.2% including drift."),
}


def contract():
    parts = json.loads((SOURCE / "components.json").read_text())
    byref = {p["ref"]: p for p in parts}
    with (GATE / "parts.csv").open() as stream:
        gate = {r["proposal"]: r for r in csv.DictReader(stream)}
    assert set(gate) == set(ADD)
    for i, (ref, (donor, _, _, _, note)) in enumerate(ADD.items()):
        obj = deepcopy(byref[donor])
        obj.update(ref=ref, note=note, x=round(88.9 + 127 * (i % 4), 2), y=round(1651 + 93.98 * (i // 4), 2))
        if ref in ("R44", "R45", "R46"):
            obj["part"] = "499k 0.1%" if ref == "R44" else "309k 0.1%"
            obj["source"] = ""
        for pin, net in zip(obj["pins"], gate[ref]["pin_order"].split(), strict=True):
            pin["net"] = net
        parts.append(obj)
    return parts


def build(dest):
    parts = contract()
    refs = {p["ref"]: p for p in parts}
    b = k.LoadBoard(str(SOURCE / "power.kicad_pcb"))
    k.KIID.SeedGenerator(53001)
    b.Add(k.NETINFO_ITEM(b, "/START_SENSE"))
    b.BuildListOfNets()
    for ref, (donor, x, y, angle, _) in ADD.items():
        f = b.FindFootprintByReference(donor).Duplicate()
        b.Add(f)
        f.SetReference(ref)
        f.SetPosition(pt(x, y))
        f.SetOrientationDegrees(angle)
        f.SetValue(refs[ref]["part"])
        for pin in refs[ref]["pins"]:
            f.FindPadByNumber(pin["number"]).SetNet(b.FindNet("/" + pin["net"]))
    for d in b.GetDrawings():
        if isinstance(d, k.PCB_TEXT):
            if d.GetText() == "C51 POWER S2":
                d.SetText("C53 POWER S2")
            if d.GetText() == "U11":
                label = d.Duplicate()
                label.SetText("U18")
                label.SetPosition(pt(59.45, 54.9))
                b.Add(label)

    def line(net, *points, layer=0, w=0.24):
        for a, z in zip(points, points[1:]):
            t = k.PCB_TRACK(b)
            t.SetLayer(layer)
            t.SetNet(b.FindNet("/" + net))
            t.SetWidth(k.FromMM(w))
            t.SetStart(pt(*a))
            t.SetEnd(pt(*z))
            b.Add(t)

    def via(net, x, y):
        t = k.PCB_VIA(b)
        t.SetPosition(pt(x, y))
        t.SetWidth(k.F_Cu, k.FromMM(0.65))
        t.SetDrill(k.FromMM(0.3))
        t.SetNet(b.FindNet("/" + net))
        b.Add(t)

    # Split the existing protected logic feed for U18's local bypass.
    for t in list(b.GetTracks()):
        if (
            t.GetNetname() == "/PROTECTED"
            and k.ToMM(t.GetStart()) == (56.45, 48.95)
            and k.ToMM(t.GetEnd()) == (67.5, 48.95)
        ):
            t.SetEnd(pt(60.25, 48.95))
            line("PROTECTED", (60.25, 48.95), (67.5, 48.95), w=0.32)
            break
    else:
        raise ValueError("Missing protected feed")
    line("PROTECTED", (60.25, 48.95), (60.25, 52.15), (61, 52.9), (63.05, 52.9), (63.05, 54.7), w=0.32)
    via("REF25", 49.675, 46.25)
    line("REF25", (49.675, 46.25), (51.925, 48.5), (56, 48.5), (59.1, 51.6), (61.7, 51.6), layer=2)
    via("REF25", 61.7, 51.6)
    line("REF25", (61.7, 51.6), (63.05, 51.6))
    line("VANA", (67.625, 43.3), (67.625, 44.65))
    via("VANA", 67.625, 44.65)
    line("VANA", (67.625, 44.65), (69, 46.025), (69, 49.2), layer=2)
    via("VANA", 69, 49.2)
    line("VANA", (69, 49.2), (69.85, 49.2), (70.2, 49.55), (70.2, 50.55))
    line("REG_EN", (68.95, 42.85), (70.4, 44.3), (70.4, 52.6), layer=2)
    via("REG_EN", 70.4, 52.6)
    line(
        "REG_EN",
        (70.4, 52.6),
        (68.825, 52.6),
        (68.825, 53.05),
        (68.35, 53.525),
        (65.575, 53.525),
        (64.95, 52.9),
    )
    line("REG_EN", (64.95, 52.9), (64.95, 54.6))
    line("START_SENSE", (64.95, 51.6), (65.8, 51.6), (66.6, 50.8), (66.6, 49.95))
    line("START_SENSE", (66.6, 50.8), (67.175, 50.8))
    line("START_SENSE", (67.175, 50.8), (67.425, 50.55), (68.375, 50.55))
    line("START_SENSE", (67.175, 50.8), (67.175, 52.6))
    for a, z in [
        ((61.15, 54.7), (61.15, 55.95)),
        ((64.95, 49.95), (63.75, 49.95)),
        ((64.95, 52.25), (65.975, 52.25)),
        ((66.6, 54.6), (66.6, 55.65)),
    ]:
        via("GND", *z)
        line("GND", a, z, w=0.28)
    b.BuildConnectivity()
    k.ZONE_FILLER(b).Fill(b.Zones())
    dest.mkdir(exist_ok=True, parents=True)
    k.SaveBoard(str(dest / "power.kicad_pcb"), b)
    lib = "RMX_C12.pretty"
    shutil.copytree(SOURCE / lib, dest / lib, dirs_exist_ok=True)
    shutil.copy(SOURCE / "power.kicad_pro", dest)
    generate(
        dest,
        "C53W",
        "power",
        parts,
        [
            (20.32, 17.78, "AFX-1000C C53 POWER S2 / C49 INSERT / C48B PANEL / ENGINEERING HOLD"),
            (20.32, 25.4, "CAPTIVE 5.1 V SUPPLY / J4 DIRECT TAILS / J3 INSERT ONLY"),
            (20.32, 482.6, "REG5 / U4 PIN 6 VIA R30 / U11 + U18 OPEN DRAIN / FORCED PWM / R15 1.30k"),
            (20.32, 675.64, "U5 C GRADE / U6 CLEAR_N = !ARMED OR FAULT_N / U7 ADJUSTABLE RESET"),
            (20.32, 789.94, "REG5 WINDOW / READY FALL TRIP / U15 LATCH / UV ON INSERT5 / UNPLUG TO ISOLATE"),
            (20.32, 1318.26, "R42 6.19k / C49 INSERT / R38 100k / U14 G18 SENSE ON / R34 100k / C34 100n"),
            (20.32, 1597.66, "U18 REGULATOR ENABLE / R43 SELECT 128.05 TO 130.00k IN SERVICE / R45 FEEDBACK"),
        ],
        page=(550, 1828),
        flags=[],
    )
    for name in ("fp-lib-table", "bom.csv", "power.kicad_sch"):
        path = dest / name
        path.write_text(
            path.read_text()
            .replace("KICAD10_", "KICAD9_")
            .replace("Standalone RMX - power", "AFX-1000C power")
        )


if __name__ == "__main__":
    build(ROOT / "power")


def audit():
    import c51_route

    report = c51_route.audit(ROOT, build=build, contract=contract)
    board = k.LoadBoard(str(ROOT / "power/power.kicad_pcb"))
    old = k.LoadBoard(str(SOURCE / "power.kicad_pcb"))
    assert any(isinstance(t, k.PCB_TEXT) and t.GetText() == "C53 POWER S2" for t in board.GetDrawings())
    for f in old.GetFootprints():
        ref = f.GetReference()
        fp = board.FindFootprintByReference(ref)
        assert (
            f.GetPosition() == fp.GetPosition() and f.GetOrientationDegrees() == fp.GetOrientationDegrees()
        ), ref
    assert (
        len(board.GetFootprints()) == len(old.GetFootprints()) + len(ADD) == 117
    )  # Includes four mounting holes.
    sense = [t for t in board.GetTracks() if t.GetNetname() == "/START_SENSE"]
    assert sense and all(t.GetLayer() == k.F_Cu and not isinstance(t, k.PCB_VIA) for t in sense)
    report["meta"]["sense_mm"] = round(sum(t.GetLength() for t in sense) / 1e6, 3)
    report["paste"] = {
        ref: sum(p.IsOnLayer(k.F_Paste) for p in board.FindFootprintByReference(ref).Pads()) for ref in ADD
    }
    assert report["paste"] == {ref: 5 if ref == "U18" else 2 for ref in ADD}
    return report
