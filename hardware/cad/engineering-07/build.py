"""Derive the S07 review candidate from the saved ES9292QPRO trial."""

import json
import sys
import shutil
import subprocess
from hashlib import sha256
from pathlib import Path
import pcbnew as k

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from ess9292_routing import build as trial

if not __debug__:
    raise RuntimeError("Enable Python assertions")
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=False)
src = HERE.parent / "ess9292_routing/signal"
if (
    sha256((src / trial.BOARD).read_bytes()).hexdigest()
    != json.loads((HERE / "audit.json").read_text())["before_sha256"]
):
    raise ValueError("S06 trial changed. Reassess the placement and routes before replay.")
for item in [
    *src.glob("*.kicad_sch"),
    *src.glob("*.kicad_pro"),
    *src.glob("*.kicad_dru"),
    src / "sym-lib-table",
    src / "fp-lib-table",
]:
    shutil.copy2(item, out / item.name)
shutil.copytree(src / "libraries", out / "libraries")
b = k.LoadBoard(str(src / trial.BOARD))


def xy(pt):
    return tuple(round(x / 1e6, 6) for x in pt)


def fp(ref):
    return b.FindFootprintByReference(ref)


def pad(n):
    return fp("A_U201").FindPadByNumber(str(n))


def net(n):
    return pad(n).GetNet() if isinstance(n, int) else b.FindNet(n)


G = "LINK_AGND"


def via(n, pt, tag):
    trial.add_via(b, net(n), pt, 0.6, "S07" + str(tag))


def line(n, pts, l, tag, w=0.2):
    for i, (a, c) in enumerate(zip(pts, pts[1:])):
        trial.add_trace(b, net(n), a, c, l, w, "S07" + str(tag) + "_" + str(i))


def cap(num, x, y, angle, layer, ground, refpos):
    f = fp(f"A_C{num}")
    g = f.FindPadByNumber("2")
    old = {210: (88.526681, 62.952954), 211: (81.702046, 69.933319)}.get(num, xy(g.GetPosition()))
    tr = [
        t
        for t in b.GetTracks()
        if t.GetNetname() == G and xy(t.GetStart()) == old and t.GetLayer() == f.GetLayer()
    ]
    assert len(tr) == 1, (num, old)
    tip = xy(tr[0].GetEnd())
    for t in list(b.GetTracks()):
        if t == tr[0] or (isinstance(t, k.PCB_VIA) and xy(t.GetPosition()) == tip):
            b.Remove(t)
            t.thisown = False
    if f.GetLayer() != layer:
        f.Flip(f.GetPosition(), k.FLIP_DIRECTION_TOP_BOTTOM)
    f.SetOrientationDegrees(angle)
    f.SetPosition(trial.mm(x, y))
    f.Reference().SetPosition(trial.mm(*refpos))
    f.Reference().SetTextAngleDegrees(0)
    gnd = xy(g.GetPosition())
    # C209 shares the nearby C208 return stitch.
    if num != 209:
        via(G, ground, "g" + str(num))
    bends = {209: (102.61, 68.97), 210: (94.55, 64.425), 214: (95.175, 66.425), 215: (98.35, 69.19)}
    points = [gnd, bends[num], ground] if num in bends else [gnd, ground]
    line(G, points, layer, "g" + str(num), 0.4)
    return xy(f.FindPadByNumber("1").GetPosition())


def strip(ns):
    names = {net(i).GetNetname() for i in ns}
    for t in list(b.GetTracks()):
        if t.GetNetname() in names:
            b.Remove(t)
            t.thisown = False


def unroute(ns):
    by_id = {t.m_Uuid.AsString(): t for t in b.GetTracks()}
    for n in ns:
        path = json.loads((src.parent / "routes.json").read_text())[str(n)]["path"]
        for i in range(len(path) - 1):
            t = by_id[trial.uid(f"pin{n}_{i}").AsString()]
            b.Remove(t)
            t.thisown = False


strip([6, 14, 21, 23, 24])
unroute([1, 30, 44, 45, 4, 5, 7, 8, 10, 12, 13, 15, 16, 19, 20, 25, 35])


def pair(n, a, c, pt):
    # Land both branches directly at the pin escape via.
    line(n, [xy(pad(n).GetPosition()), pt], 0, n)
    via(n, pt, n)
    line(n, [pt, a] if n == 6 else [pt, (95.275 if n == 14 else 95.175, a[1]), a], 2, str(n) + "b", 0.4)
    line(n, [pt, c], 0, str(n) + "f", 0.4)


pair(
    14,
    cap(212, 94.95, 77, -90, 2, (94.95, 77.5), (97.25, 77)),
    cap(213, 98.35, 75.6025, -90, 0, (98.35, 75.85), (100.1, 75.6)),
    (96.55, 74.25),
)
pair(
    21,
    cap(214, 94.95, 67.9, 90, 2, (96.45, 65.15), (97.25, 67.9)),
    cap(215, 98.35, 69.3975, 90, 0, (98.12, 69.42), (100.1, 69.4)),
    (96.55, 70.75),
)
pair(
    6,
    cap(203, 90.275, 75.55, 180, 2, (87.75, 75.55), (90.275, 78)),
    cap(204, 90.3975, 79.25, 180, 0, (89.045, 78.1), (90.4, 81)),
    (91.75, 77.45),
)
fp("A_R606").SetPosition(trial.mm(96.5, 62.16))
# Keep the existing R611 return off the new C209 backside land.
for item in list(b.GetTracks()):
    if item.GetNetname() == G and xy(item.GetEnd()) == (101.5, 69.755):
        b.Remove(item)
        item.thisown = False
via(G, (100.95, 68.9), "r611")
line(G, [(101.5, 70.5875), (101.5, 69.45), (100.95, 68.9)], 0, "r611", 0.3)
cp = cap(209, 100.75, 68.97, 0, 2, (103.425, 69.785), (100.15, 67.2))
u = cap(210, 96.9, 65.3, 180, 0, (94.55, 63.82), (98.6, 62.7))
v = cap(211, 97.95, 65.56, 90, 2, (96.85, 64.2075), (98.8, 63.55))
line(23, [(95.44, 69.75), (96.3, 69.75), (96.65, 69.4), (96.85, 69.4)], 0, 23)
via(23, (96.85, 69.4), 23)
line(23, [(96.85, 69.4), (97.53, 68.72), (99.1475, 68.72), cp], 2, "23b", 0.3)
line(24, [(95.44, 69.25), (96.15, 69.25), (96.6, 68.8), (96.6, 68.15)], 0, 24)
via(24, (96.6, 68.15), 24)
line(24, [(96.6, 68.15), (96.6, 67.075), u], 0, "24f", 0.35)
line(24, [(96.6, 68.15), (97.8375, 66.9125), v], 2, "24b", 0.35)

# Route indexes use the S06 trial stack order. The ADC bias branches start at the new reference vias.
for key, row in json.loads((HERE / "routes.json").read_text()).items():
    n = int(key)
    pts = row["path"]
    assert row["net"] == pad(n).GetNetname()
    for i, (a, c) in enumerate(zip(pts, pts[1:])):
        tag = f"p{n}r{i}"
        if a[2] == c[2]:
            line(n, [a[:2], c[:2]], trial.LAYERS[a[2]], tag)
        else:
            assert a[:2] == c[:2]
            via(n, a[:2], tag)
# Stitch the reference planes at each end of the rerouted DAC data span.
via(G, (164.45, 81.75), "dac_return_header")
via(G, (88.35, 67.45), "dac_return_codec")
labels = {trial.LABEL: trial.LABEL.replace("S06", "S07"),
          "AFX-1000   SIGNAL   S06": "AFX-1000   SIGNAL   S07"}
for note in b.GetDrawings():
    if isinstance(note, k.PCB_TEXT) and note.GetText() in labels:
        note.SetText(labels.pop(note.GetText()))
if labels:
    raise ValueError(f"Missing revision markings {labels}")
trial.save(out, b)


def report(name, cmd):
    subprocess.run(
        ["kicad-cli", *cmd[:-1], "--format", "json", "--severity-all", "-o", name + ".json", cmd[-1]],
        check=True,
        cwd=out,
    )
    data = json.loads((out / (name + ".json")).read_text())
    assert not data["ignored_checks"]
    return data


for name, args in [("drc", ["--refill-zones", "--save-board"]), ("reload", [])]:
    data = report(name, ["pcb", "drc", *args, "--all-track-errors", "--schematic-parity", trial.BOARD])
    for field in ["violations", "unconnected_items", "schematic_parity"]:
        if data[field]:
            raise ValueError((name, field, data[field][:2]))
erc = report("erc", ["sch", "erc", "signal_main.kicad_sch"])
assert not any(s["violations"] for s in erc["sheets"])
