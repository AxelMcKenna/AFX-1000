"""Build the experimental S06 codec layout without changing either source."""

import hashlib
import json
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from xml.etree import ElementTree as ET

import pcbnew as pcb

HERE = Path(__file__).resolve().parent
S = HERE.parent / "engineering-06/signal"
T = HERE.parent / "ess9292_trial"
FP = "ES9292QPRO_TRIAL_ONLY_UNVERIFIED"
BOARD = "signal_main.kicad_pcb"
RELEASE = {"b5770791-0c62-4f89-b2aa-6ed59a4450d1", "9b01529e-1ecd-4969-a2a1-53c51613463d"}
ANGLES = 90
LAYERS = [0, 6, 8, 12, 2]
DOC = "SIGNAL S06   /   ESS A_U201 PENDING   /   DO NOT FABRICATE"
LABEL = "S06 TRIAL   /   ES9292QPRO GEOMETRY UNVERIFIED   /   DO NOT FABRICATE"


def uid(k):
    return pcb.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, "afx1000/ess9292_routing/" + str(k))))


def mm(x, y):
    return pcb.VECTOR2I(round(1e6 * x), round(1e6 * y))


def add_trace(b, net, start, end, layer, width, tag):
    t = pcb.PCB_TRACK(b)
    t.SetStart(mm(*start))
    t.SetEnd(mm(*end))
    t.SetWidth(pcb.FromMM(width))
    t.SetLayer(layer)
    t.SetNet(net)
    t.SetUuid(uid(tag))
    b.Add(t)


def add_via(b, net, pos, width, tag):
    t = pcb.PCB_VIA(b)
    t.SetPosition(mm(*pos))
    t.SetDrill(pcb.FromMM(0.3))
    t.SetWidth(pcb.FromMM(width))
    t.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
    t.SetNet(net)
    t.SetUuid(uid(tag))
    b.Add(t)


def inputs(out):
    meta = json.loads((T / "review.json").read_text())
    assert hashlib.sha256((S / BOARD).read_bytes()).hexdigest() == meta["s06_sha256"]
    assert (
        hashlib.sha256((T / "Trial.pretty" / (FP + ".kicad_mod")).read_bytes()).hexdigest()
        == meta["footprint_sha256"]
    )
    out.mkdir(parents=True, exist_ok=False)
    shutil.copytree(S / "libraries", out / "libraries")
    shutil.copytree(T / "Trial.pretty", out / "libraries/Trial.pretty")
    for f in [
        *S.glob("*.kicad_sch"),
        S / "sym-lib-table",
        S / "signal_main.kicad_pro",
        S / "signal_main.kicad_dru",
    ]:
        shutil.copy2(f, out / f.name)
    table = (S / "fp-lib-table").read_text().rstrip()
    (out / "fp-lib-table").write_text(
        table[:-1]
        + ' (lib (name "Trial") (type "KiCad") (uri "${KIPRJMOD}/libraries/Trial.pretty") (options "") (descr "Unverified ESS trial only")))\n'
    )
    sheet = out / "A_codec.kicad_sch"
    text = sheet.read_text()
    i = text.index('(property "Reference" "A_U201"')
    j = text.rindex("(in_bom yes)", 0, i)
    assert (i - j) < 120
    text = text[:j] + text[j:].replace("(in_bom yes)", "(in_bom no)", 1).replace(
        '(property "Footprint" ""', '(property "Footprint" "Trial:' + FP + '"', 1
    )
    sheet.write_text(text)
    xml = out / "nets.xml"
    subprocess.run(
        [
            "kicad-cli",
            "sch",
            "export",
            "netlist",
            "--format",
            "kicadxml",
            "-o",
            str(xml),
            str(out / "signal_main.kicad_sch"),
        ],
        check=True,
    )
    tree = ET.parse(xml)
    comp = tree.find("./components/comp[@ref='A_U201']")
    pins = {}
    for net in tree.findall("./nets/net"):
        for node in net.findall("node[@ref='A_U201']"):
            pin = node.get("pin")
            name = net.get("name")
            ptype = node.get("pintype")
            fn = node.get("pinfunction")
            assert [fn, None if "no_connect" in ptype else name] == meta["schematic_pins"][pin]
            pins[pin] = [name, fn, ptype]
    assert len(pins) == 49
    xml.unlink()
    return comp, pins


def board(out):
    comp, pins = inputs(out)
    b = pcb.LoadBoard(str((S / BOARD).resolve()))
    remove = [z for z in b.Zones() if z.m_Uuid.AsString() in RELEASE]
    assert len(remove) == 2 and all(z.GetIsRuleArea() for z in remove)
    for z in remove:
        b.Remove(z)
    (note,) = [o for o in b.GetDrawings() if isinstance(o, pcb.PCB_TEXT) and o.GetText() == DOC]
    note.SetText(LABEL)
    fp = pcb.FootprintLoad(str(out / "libraries/Trial.pretty"), FP)
    fp.SetFPID(pcb.LIB_ID("Trial", FP))
    b.Add(fp)
    fp.SetReference("A_U201")
    fp.SetValue(comp.findtext("value"))
    fp.SetUuid(uid("fp"))
    fp.GetField("Datasheet").SetText(comp.findtext("datasheet"))
    fp.SetPosition(mm(92, 72))
    fp.SetOrientationDegrees(ANGLES)
    fp.Reference().SetPosition(mm(85.2, 76.1))
    path = (
        b.FindFootprintByReference("A_R214").GetPath().AsString().rsplit("/", 1)[0]
        + "/"
        + comp.findtext("tstamps")
    )
    fp.SetPath(pcb.KIID_PATH(path))
    for i, obj in enumerate([*fp.GraphicalItems(), *fp.GetFields(), *fp.Pads()]):
        obj.SetUuid(uid("fp_" + str(i)))
    for p in fp.Pads():
        n = p.GetNumber()
        if not n:
            continue
        name, fn, ptype = pins[n]
        net = b.FindNet(name)
        if not net:
            net = pcb.NETINFO_ITEM(b, name)
            b.Add(net)
        p.SetNet(net)
        p.SetPinFunction(fn)
        p.SetPinType(ptype)
        if name == "LINK_AGND" and n != "49":
            x, y = (v / 1e6 for v in p.GetPosition())
            a, beta = x - 92, y - 72
            dx, dy = round(a / 3.44) if abs(a) > 3 else 0, round(beta / 3.44) if abs(beta) > 3 else 0
            if n == "48":
                assert (x, y) == (88.56, 74.75)
                pts = [(x, y), (88.9, 74.75), (89.2, 74.45), (89.65, 74.45)]
            else:
                pts = [(x, y), (x - 0.94 * dx, y - 0.94 * dy)]
            for i, (a, c) in enumerate(zip(pts, pts[1:])):
                add_trace(b, net, a, c, 0, 0.2, f"g{n}_{i}")
    for x in [-1, 0, 1]:
        for y in [-1, 0, 1]:
            add_via(b, b.FindNet("LINK_AGND"), (92 + x * 1.36, 72 + y * 1.36), 0.65, f"ep_{x}_{y}")
    return b, fp


def save(out, b):
    pcb.SaveBoard(str(out / BOARD), b)
    shutil.copy2(S / "signal_main.kicad_pro", out / "signal_main.kicad_pro")


STITCHES = [
    (89.7, 65.90),
    (162.15, 81.65),
    (85.4, 64.4),
    (86, 70.9),
    (86.10, 71.7),
    (86.8, 78.75),
    (87.2, 79.55),
    (97.95, 81.45),
    (87.2, 67.2),
]


def apply(b, fp, ledger):
    for i, point in enumerate(STITCHES):
        add_via(b, b.FindNet("LINK_AGND"), point, 0.6, f"stitch{i}")
    for pin, row in ledger.items():
        pad = fp.FindPadByNumber(pin)
        net = pad.GetNet()
        path = row["path"]
        assert row["net"] == pad.GetNetname()
        assert tuple(mm(*path[0][:2])) == tuple(pad.GetPosition()) and path[0][2] == 0
        for i, (a, c) in enumerate(zip(path, path[1:])):
            tag = f"pin{pin}_{i}"
            if a[2] == c[2]:
                add_trace(b, net, a[:2], c[:2], LAYERS[a[2]], 0.2, tag)
            else:
                assert a[:2] == c[:2]
                add_via(b, net, a[:2], 0.6, tag)


def check(out):
    for report, extra in [("drc", ["--refill-zones", "--save-board", "--all-track-errors"]), ("reload", [])]:
        subprocess.run(
            [
                "kicad-cli",
                "pcb",
                "drc",
                *extra,
                "--schematic-parity",
                "--severity-all",
                "--format",
                "json",
                "-o",
                report + ".json",
                BOARD,
            ],
            cwd=out,
            check=True,
        )
        data = json.loads((out / (report + ".json")).read_text())
        for key in ("ignored_checks", "violations", "unconnected_items", "schematic_parity"):
            if data[key]:
                raise ValueError((report, key, data[key]))
    subprocess.run(
        [
            "kicad-cli",
            "sch",
            "erc",
            "--severity-all",
            "--format",
            "json",
            "-o",
            "erc.json",
            "signal_main.kicad_sch",
        ],
        cwd=out,
        check=True,
    )
    data = json.loads((out / "erc.json").read_text())
    if data["ignored_checks"] or any(s["violations"] for s in data["sheets"]):
        raise ValueError("ERC failed. Inspect erc.json")
    with (out / "audit.json").open("w") as f:
        subprocess.run([sys.executable, str(HERE / "audit.py"), str(out)], stdout=f, check=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    out = Path(sys.argv[1]).resolve()
    b, fp = board(out)
    apply(b, fp, json.loads((HERE / "routes.json").read_text()))
    save(out, b)
    check(out)
