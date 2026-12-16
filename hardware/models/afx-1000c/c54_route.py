"""C54 W, delayed Seed VIN on the C53 two-layer board. Run with KiCad 9 Python."""

import json
import shutil
from copy import deepcopy
from pathlib import Path

import pcbnew as k
from c46_power import pt

from hardware.electronics.common.flat_schematic import generate

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "c53/power"
ROOT = BASE / "c54"
LIB = "RMX_C12"
MPN = "TPS22953DQCR"
DATA = "https://www.ti.com/lit/ds/symlink/tps22953.pdf"
ADD = {
    "U19": (None, 40.85, 25.65, -90),
    "C40": ("C5", 44.4, 23.75, 90),
    "C41": ("C5", 37.8, 24.9, 90),
    "C42": ("C37", 41.8, 21.05, 0),
}


def package():
    # DQC0010A, TI SLVSCT5D. Two separate EP paste windows, no open via in paste.
    rows = [
        '(footprint "DQC0010A" (version 20241229) (generator "pcbnew")',
        '(layer "F.Cu") (attr smd) (descr "TI DQC0010A WSON 2 x 3 mm TPS22953DQCR")',
        '(property "Reference" "REF**" (at 0 -2 0) (layer "F.SilkS") (hide yes) (effects (font (size 1 1) (thickness 0.15))))',
        '(property "Value" "DQC0010A" (at 0 2 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))',
        '(fp_rect (start -1.45 -1.75) (end 1.45 1.75) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))',
        '(fp_rect (start -1 -1.5) (end 1 1.5) (stroke (width 0.1) (type default)) (fill none) (layer "F.Fab"))',
        '(fp_circle (center -0.96 -1.54) (end -0.81 -1.54) (stroke (width 0.10) (type default)) (fill solid) (layer "F.SilkS"))',
    ]
    for i in range(1, 11):
        x, y = (-0.95, (i - 3) * 0.5) if i <= 5 else (0.95, (8 - i) * 0.5)
        rows.append(
            f'(pad "{i}" smd roundrect (at {x} {y}) (size 0.5 0.25) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))'
        )
    rows.append(
        '(pad "11" smd roundrect (at 0 0) (size 0.84 2.4) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.059524))'
    )
    for y in (-0.64, 0.64):
        rows.append(
            f'(pad "" smd roundrect (at 0 {y}) (size 0.8 1.08) (layers "F.Paste") (roundrect_rratio 0.0625))'
        )
    return "\n".join(rows + [")"]) + "\n"


def contract():
    parts = json.loads((SOURCE / "components.json").read_text())
    refs = {p["ref"]: p for p in parts}
    for n in (43, 44, 45, 46):
        p = refs["R" + str(n)]
        if n == 43:
            p.update(
                part="129k 0.1%",
                note="KOA RN73H2ATTD1293B25 only. Check 0.5% installed. Keep away from R10 stock.",
                source="https://www.koaspeer.com/pdfs/RN73H.pdf",
            )
        else:
            p["note"] = p["note"].replace("Check 0.2%", "Check 0.5%")
    j = refs["J4"]
    assert [pin["net"] for pin in j["pins"]] == ["STAR5", "GND", "STAR5", "GND"]
    j["pins"][0].update(net="VIN_SEED", name="VIN_SEED")
    j["note"] = "Pin 1 switched by U19. Pin 3 remains STAR5. Never join 1 and 3."
    u = deepcopy(refs["U4"])
    u.update(
        ref="U19",
        part=MPN,
        footprint=LIB + ":DQC0010A",
        source=DATA,
        note="Pin 1 dot. Solder EP to GND. Do not substitute TPS22954. PG unused. SNS at OUT.",
        x=88.9,
        y=1879.6,
    )
    for pin, name, net in zip(
        u["pins"],
        "IN IN BIAS EN GND CT PG SNS OUT OUT EP".split(),
        "STAR5 STAR5 PROTECTED REG_EN GND SEED_CT NC VIN_SEED VIN_SEED VIN_SEED GND".split(),
        strict=True,
    ):
        pin.update(name=name, net=None if net == "NC" else net)
    parts.append(u)
    for i, (ref, net) in enumerate([("C40", "STAR5"), ("C41", "SEED_CT"), ("C42", "PROTECTED")]):
        c = deepcopy(refs[ADD[ref][0]])
        c.update(ref=ref, x=215.9 + i * 127, y=1879.6, note="U19 local bypass.")
        c["pins"][0]["net"] = net
        if ref == "C41":
            c.update(
                part="1nF 50V X7R",
                note="U19 rise control. CL21B102KBCNNNC. 25 V minimum.",
                source="https://www.lcsc.com/product-detail/C46653.html",
            )
        parts.append(c)
    return parts


def build(dest):
    parts = contract()
    refs = {p["ref"]: p for p in parts}
    dest.mkdir(exist_ok=True, parents=True)
    lib = LIB + ".pretty"
    shutil.copytree(SOURCE / lib, dest / lib, dirs_exist_ok=True)
    shutil.copy(SOURCE / "power.kicad_pro", dest)
    (dest / lib / "DQC0010A.kicad_mod").write_text(package())
    b = k.LoadBoard(str(SOURCE / "power.kicad_pcb"))
    k.KIID.SeedGenerator(54001)
    for n in ["/VIN_SEED", "/SEED_CT", "unconnected-(U19-PG-Pad7)"]:
        b.Add(k.NETINFO_ITEM(b, n))
    b.BuildListOfNets()
    b.FindFootprintByReference("R43").SetValue(refs["R43"]["part"])
    b.FindFootprintByReference("J4").FindPadByNumber("1").SetNet(b.FindNet("/VIN_SEED"))
    for ref, (donor, x, y, angle) in ADD.items():
        if donor:
            f = b.FindFootprintByReference(donor).Duplicate()
        else:
            f = k.FootprintLoad(str(dest / lib), "DQC0010A")
            f.SetFPID(k.LIB_ID(LIB, "DQC0010A"))
        b.Add(f)
        f.SetReference(ref)
        f.SetPosition(pt(x, y))
        f.SetOrientationDegrees(angle)
        f.SetValue(refs[ref]["part"])
        for pin in refs[ref]["pins"]:
            pad = f.FindPadByNumber(pin["number"])
            pad.SetNet(b.FindNet("/" + pin["net"] if pin["net"] else "unconnected-(U19-PG-Pad7)"))
            if not donor:
                pad.SetPinFunction(pin["name"])
                pad.SetPinType("passive")
    for d in list(b.GetDrawings()):
        if isinstance(d, k.PCB_TEXT):
            if d.GetText() == "C53 POWER S2":
                d.SetText("C54 POWER S2")
            if d.GetText() == "U1":
                d.SetPosition(pt(38.1, 20.75))
                label = d.Duplicate()
                label.SetText("U19")
                label.SetPosition(pt(38.0, 22.15))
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

    for t in list(b.GetTracks()):
        if (
            t.GetNetname() == "/STAR5"
            and k.ToMM(t.GetStart()) == (37.0, 36.0)
            and k.ToMM(t.GetEnd()) == (37.0, 31.5)
        ):
            b.Remove(t)
            break
    else:
        raise ValueError("Missing old J4.1 feed")
    for t in list(b.GetTracks()):
        if (
            t.GetNetname() == "/STAR5"
            and k.ToMM(t.GetStart()) == (46.5, 27.0)
            and k.ToMM(t.GetEnd()) == (42.0, 31.5)
        ):
            b.Remove(t)
            break
    else:
        raise ValueError("Missing STAR5 trunk")
    line("STAR5", (46.5, 27), (46.5, 28.6), (43.6, 31.5), (42, 31.5), w=1.4)
    line("STAR5", (46.5, 24.7), (44.4, 24.7), (42.35, 24.7), w=0.76)
    line("STAR5", (42.35, 24.7), (41.85, 24.7), (41.35, 24.7), w=0.25)
    line("STAR5", (41.35, 24.7), (41.35, 24.10), (41.85, 24.10), (42.45, 24.7), w=0.25)
    line("PROTECTED", (39.75, 18), (39.75, 19.5), (40.85, 20.6), (40.85, 21.05), (40.85, 24.7), w=0.25)
    line("REG_EN", (40.35, 24.7), (40.35, 24.07), (40.08, 23.8), w=0.22)
    via("REG_EN", 40.08, 23.8)
    line(
        "REG_EN",
        (40.08, 23.8),
        (43.08, 26.8),
        (68.9, 26.8),
        (69.9, 27.8),
        (69.9, 41.9),
        (68.95, 42.85),
        w=0.22,
        layer=2,
    )
    line("GND", (39.85, 24.7), (39.85, 25.65), w=0.25)
    line("GND", (39.15, 25.65), (40.85, 25.65), (43.1, 25.65), w=0.53)
    for a, z in [
        ((44.4, 22.8), (44.4, 21.55)),
        ((42.75, 21.05), (42.75, 19.85)),
        ((37.8, 23.95), (36.75, 23.95)),
    ]:
        line("GND", a, z, w=0.39)
        via("GND", *z)
    via("GND", 39.15, 25.65)
    via("GND", 43.1, 25.65)
    line("SEED_CT", (39.85, 26.6), (38.55, 26.6), (37.8, 25.85), w=0.22)
    line("VIN_SEED", (40.85, 26.6), (41.35, 26.6), (41.85, 26.6), w=0.25)
    for x in (41.35, 41.85):
        line("VIN_SEED", (x, 26.6), (x, 27.4), w=0.25)
    line("VIN_SEED", (41.35, 27.4), (41.85, 27.4), (41.85, 30.05), w=0.95)
    for x in (41.45, 42.25):
        via("VIN_SEED", x, 30.05)
        line("VIN_SEED", (41.85, 30.05), (x, 30.05), w=0.67)
        line("VIN_SEED", (41.85, 30.05), (x, 30.05), w=0.67, layer=2)
    line("VIN_SEED", (41.85, 30.05), (41.85, 30.85), (37, 35.7), (37, 36), w=1.0, layer=2)
    b.BuildConnectivity()
    k.ZONE_FILLER(b).Fill(b.Zones())
    k.SaveBoard(str(dest / "power.kicad_pcb"), b)
    notes = []
    import re

    for text, x, y in re.findall(
        r'^\(text "([^"]+)" \(at ([.\d]+) ([.\d]+) 0\)', (SOURCE / "power.kicad_sch").read_text(), re.M
    ):
        text = text.replace("C53 POWER", "C54 POWER").replace(
            "R43 SELECT 128.05 TO 130.00k IN SERVICE", "R43 KOA 129k 0.1% / TOTAL ERROR 0.5%"
        )
        notes.append((float(x), float(y), text))
    assert len(notes) == 7
    notes.append(
        (20.32, 1823.72, "U19 / DELAYED SEED VIN / J4 PIN 1 ONLY / REG_EN SHARED WITH U4 / ENGINEERING HOLD")
    )
    generate(dest, "C54W", "power", parts, notes, page=(550, 1956), flags=[])
    for name in ("fp-lib-table", "power.kicad_sch"):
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
    for f in old.GetFootprints():
        ref = f.GetReference()
        fp = board.FindFootprintByReference(ref)
        assert (
            f.GetPosition() == fp.GetPosition() and f.GetOrientationDegrees() == fp.GetOrientationDegrees()
        ), ref
        for pad in f.Pads():
            if not pad.GetNumber():
                continue
            n = fp.FindPadByNumber(pad.GetNumber()).GetNetname()
            assert n == ("/VIN_SEED" if (ref, pad.GetNumber()) == ("J4", "1") else pad.GetNetname()), ref
    u = board.FindFootprintByReference("U19")
    assert k.ToMM(u.FindPadByNumber("1").GetPosition()) == (41.85, 24.7)
    assert k.ToMM(u.FindPadByNumber("11").GetSize()) == (0.84, 2.4)
    assert not u.FindPadByNumber("11").IsOnLayer(k.F_Paste)
    assert (
        sorted(k.ToMM(p.GetSize()) for p in u.Pads() if p.IsOnLayer(k.F_Paste))
        == [(0.5, 0.25)] * 10 + [(0.8, 1.08)] * 2
    )
    en = [t for t in board.GetTracks() if t.GetNetname() == "/REG_EN" and not isinstance(t, k.PCB_VIA)]
    report["meta"]["total_enable_trace_mm"] = round(sum(t.GetLength() for t in en) / 1e6, 3)
    report["paste"] = {
        ref: sum(p.IsOnLayer(k.F_Paste) for p in board.FindFootprintByReference(ref).Pads()) for ref in ADD
    }
    assert report["paste"] == dict(U19=12, C40=2, C41=2, C42=2)
    return report
