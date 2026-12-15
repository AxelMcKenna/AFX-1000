"""Single source of truth for the face artwork, printable internals, and wiring."""

import csv
import json
import math

from c09_controller import ROOT

BEATS = ["1/16", "1/8", "1/4", "1/2", "3/4", "1", "2", "4"]
CAP_TEXT = ["", "", "", "−", "+", "", "", "", "", "", "", "", "", "1", "2", "3", "4", "", ""] + [
    f"{i:02}" for i in range(1, 11)
]
# The tangent on the taper between the two circles meets the stop before
# the round tip. Both the fixed post and tip lie 25.5 mm from the pivot.
ARM, HUB, TIP, POST, STOP = 25.5, 8, 6, 2.5, 39
CONTACT = math.asin((HUB + POST) / ARM) - math.asin((HUB - TIP) / ARM)
LIMIT = round(STOP - math.degrees(CONTACT), 4)
ANCHOR, PEG = [304, 53], 13
OUT = ROOT / "mechanical"
W, H, SEAM = 334, 157, 186
screws = [[x, y] for x in (6, 179, 193, 328) for y in (6, 151)]
boards = {"matrix": [12, 33], "insert": [222, 33]}
potnames = "INPUT OUTPUT LOW MID HIGH DEPTH LEVEL PITCH TIME CHARACTER".split()
pots = [
    [17, 26],
    [105, 22],
    [52, 78],
    [106, 78],
    [159, 78],
    [244, 78],
    [17, 134],
    [51, 134],
    [201, 134],
    [291, 134],
]
digits = [[x, 25] for x in (143, 158, 173)]
angles = [-140, -115, -90, -65, -40, 140, 115, 90, 65, 40]


def radial(angle, radius):
    a = math.radians(angle)
    return [round(244 + radius * math.cos(a), 2), round(78 + radius * math.sin(a), 2)]


keys = [
    [122, 18],
    [201, 19],
    [201, 37],
    [116, 38],
    [129, 38],
    [16, 61],
    [16, 88],
    [69, 56],
    [90, 56],
    [124, 56],
    [145, 56],
    [36, 112],
    [55, 112],
    [76, 112],
    [97, 112],
    [118, 112],
    [139, 112],
    [165, 112],
    [165, 135],
] + [radial(a, 44) for a in angles]
labels = [
    "Q",
    "AUTO",
    "TAP",
    "−",
    "+",
    "IN",
    "X",
    "ISO",
    "CUT",
    "TRANS",
    "GATE",
    "BANK",
    "ROLL",
    "KICK",
    "SNARE",
    "CLAP",
    "HAT",
    "REC",
    "HOLD",
] + ["BPF", "ECHO", "NOISE", "SPIRAL +", "VERB +", "HPF", "LPF", "CRUSH", "SPIRAL −", "VERB −"]
# Final routing labels are derived from the logical key table.
slides = [
    [281, 15, 9.1, 4.8, 6.7, 2.5],
    [301, 15, 9.1, 4.8, 6.7, 2.5],
    [321, 15, 9.5, 3.9, 5, 2.0],
    [313, 42, 13.2, 4.8, 8.7, 2.5],
]
leds = {}
for i, k in enumerate([*range(19, 29), 7, 8, 9, 10, 5, 6, 13, 14, 15, 16, 0, 1, 12, 17, 18]):
    x, y = keys[k]
    leds[i] = radial(angles[i], 33) if i < 10 else [x, y - 9]
for i in range(40):
    leds[25 + i] = [31 + 3.2 * (i % 20), 18 + 14 * (i // 20) + 2.5 * (i % 2)]
for i in range(4):
    leds[65 + i] = [12 + 5 * i, 112]
for i in range(3):
    leds[93 + i] = [235 + 9 * i, 78 + 23]
assert len(leds) == 72 and len(keys) == 29
positions = {}
for i, xy in enumerate(keys):
    positions["key", i] = xy
for i in range(29, 32):
    positions["key", i] = slides[0 if i == 29 else 3][:2]
for i in range(96):
    positions["LED", i] = leds[i] if i in leds else digits[(i - 69) // 8]
for i, xy in enumerate(pots):
    positions["pot", i] = xy


def write(directory, name, rows):
    with (directory / name).open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def make():
    directory = ROOT
    outdir = OUT
    coords = positions
    pts = dict(
        leverLimit=LIMIT,
        springAnchor=ANCHOR,
        springRadius=PEG,
        pots=pots,
        keys=keys,
        slides=slides,
        digits=digits,
        leds=list(leds.values()),
        screws=screws,
        boards=list(boards.values()),
    )
    (outdir / "locations.scad").write_text(
        "// Generated millimetres from upper left\n"
        + "".join(f"{k}={json.dumps(v)};\n" for k, v in pts.items())
    )
    (outdir / "positions.json").write_text(
        json.dumps(dict(pts, beats=BEATS, cap_text=CAP_TEXT), indent=2) + "\n"
    )
    matrix = json.loads((ROOT / "controller/layout.json").read_text())["placements"]

    def pin(j, p):
        x, y = matrix["J" + str(j)]
        return (12 + x, 33 + y + 2.54 * (p - 1), 9)

    out = []

    def join(net, source, dest, a, b):
        # Orthogonal route plus 15 percent slack and 12 mm stripping allowance per link.
        length = math.ceil(12 + 1.15 * sum(abs(x - y) for x, y in zip(a, b, strict=True)))
        out.append(dict(net=net, source=source, destination=dest, cut_mm=length))

    def tree(net, origin, j, p, points):
        pool = [(origin, pin(j, p))]
        while points:
            _, name, a, d, b = min((math.dist(a, b), name, a, d, b) for name, a in pool for d, b in points)
            join(net, name, d, a, b)
            pool.append((d, b))
            points.remove((d, b))

    rows = list(csv.DictReader((ROOT.parent / "c08/panel.csv").open()))
    nodes = {}

    def attach(j, p, net, name, x, y):
        nodes.setdefault((j, p, net), []).append((name, (x, y, 32)))

    for r in rows:
        kind, i = r["function"], int(r["index"])
        x, y = coords[kind, i]
        r.update(x_mm=x, y_mm=y)
        if kind == "key":
            j, p = 5 + i // 8, 2 + i % 8
            r.update(source=f"J{j}.{p}", return_or_feed=f"close to J{j}.1")
            name = f"KEY{i:02}"
            attach(j, p, f"K{i:02}", name, x, y)
            if i != 31:
                attach(j, 1, "GND", name + ".COM", x + 2, y)
        if kind == "LED":
            if i < 48:
                sw, cs = divmod(i, 16)
            elif i < 69:
                sw, cs = 3 + (i - 48) // 8, 8 + (i - 48) % 8
            elif i < 93:
                sw, cs = 3 + (i - 69) // 8, (i - 69) % 8
            else:
                sw, cs = 5, i - 80
            j, p = (2, cs + 1) if cs < 9 else (4, 16 - cs)
            r.update(source=f"J{j}.{p}", return_or_feed=f"anode to J3.{sw + 1}")
            name = f"LED{i:02}" if i in leds else r["destination"]
            attach(j, p, f"CS{cs}", name + ".K", x, y)
            if i in leds or cs == 0:
                attach(3, sw + 1, f"SW{sw}", name.split(".")[0] + ".A", x + 1, y)
        if kind == "pot":
            join(r["source"], "Seed." + r["source"], r["destination"], (154, 52, 12), (x, y, 29))
    for (j, p, net), points in nodes.items():
        tree(net, f"J{j}.{p}", j, p, points)
    for n, net in [(1, "AGND"), (3, "3V3A")]:
        a = (154, 52, 12)
        name = "Seed." + net
        for i in [6, 5, 4, 3, 2, 0, 1, 7, 8, 9]:
            x, y = pots[i]
            b = (x, y, 29)
            dest = f"RV{i + 1}.{n}"
            join(net, name, dest, a, b)
            a = b
            name = dest
    write(directory, "panel.csv", rows)
    write(directory, "cuts.csv", out)
    print("Panel links", len(out), "cut mm", sum(r["cut_mm"] for r in out))


if __name__ == "__main__":
    make()
