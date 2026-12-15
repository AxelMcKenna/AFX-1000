"""C49 W board sense locations and DC pad-to-pad sensitivity."""

import json
import subprocess
from pathlib import Path

import c46_dc as dc
import c49_ports as layout
import numpy as np
from c37_shop import table
from c47_plug_card import AMBER, GREEN, INK, PALE, sheet
from verify_c10 import rows

BASE = Path(__file__).resolve().parent
ROOT = BASE / "c49"
# label, positive, return, positive net, IC voltage reference pair, label leader
POINTS = [
    ("RUN", "SW1.2", "SW1.3", "RUN", None, (145, 48)),
    ("PROTECTED", "C2.1", "C2.2", "PROTECTED", ("U1.5", "U1.8"), (58, 63)),
    ("STAR5", "C4.1", "C4.2", "STAR5", ("U1.6", "U1.8"), (134, 62)),
    ("VIN4", "C12.1", "C12.2", "STAR5", ("U4.5", "U4.3"), (154, 129)),
    ("REG5", "C14.1", "C14.2", "REG5", ("U4.1", "U4.3"), (154, 101)),
    ("INSERT5", "J3.1", "J3.2", "INSERT5", None, (79, 119)),
    ("ILM", "R15.1", "R15.2", "MAIN_ILM", ("U1.9", "U1.8"), (63, 81)),
]


def locations(html, pcb=None):
    b = json.JSONDecoder().raw_decode(html.split("const boards=")[1])[0][1]
    assert (b["w"], b["h"]) == (94, 58)
    positions = {r["ref"]: r for r in rows(ROOT / "power-positions.csv")}
    pads = {}
    for _, hi, lo, net, target, _ in POINTS:
        for name, n in [(hi, net), (lo, "GND")] + (list(zip(target, (net, "GND"))) if target else []):
            ref, pin = name.split(".")
            part = b["parts"][ref]
            assert part["face"] == "F.Cu"
            ((_, x, y, w, h, signal),) = [pad for pad in part["pads"] if pad[0] == pin]
            assert signal == n
            pads[name] = [x, y, n]
            if ref in positions and pin == positions[ref]["marked_pad"]:
                assert (x, round(58 - y, 5)) == (
                    float(positions[ref]["pad_x_mm"]),
                    float(positions[ref]["pad_y_mm"]),
                ), (ref, x, y, positions[ref])
    if pcb:
        refs = sorted({name.split(".")[0] for name in pads})
        actual = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c49_ports.py", pcb, *refs]))
        for key, v in pads.items():
            assert actual[key] == [v], key
    return b, pads


def offsets(save, mesh):
    file = ROOT / "probe-copper.json"
    if mesh:
        copper = dc.extract(layout, "--c49")
        if save:
            file.write_text(json.dumps(copper, indent=2) + "\n")
        assert json.loads(file.read_text()) == copper
    data = json.loads(file.read_text())["W"]
    assert data["sha256"] == dc.identity("W", layout)
    assert set(data["nets"]) == {n[2:] for n in layout.NETS}
    out = []

    def pair(label, net, a, b):
        row = dict(channel=label, net=net, probe=a, reference=b)
        for i, (p, grid) in enumerate(zip(dc.pitches(net), data["nets"][net], strict=True)):
            ports = grid["ports"]
            assert grid["pitch"] == p and ports == layout.NETS["W." + net].split()
            z = np.array(grid["mOhm"])
            assert z.shape == (len(ports) - 1,) * 2 and np.allclose(z, z.T) and min(np.linalg.eigvalsh(z)) > 0
            # Force one ampere through the two terminals. Port zero is the mesh reference.
            d = np.eye(len(ports))[ports.index(a)] - np.eye(len(ports))[ports.index(b)]
            row[f"grid{i}_per_mm"] = p
            row[f"R{i}_mOhm"] = round(float(d[1:] @ z @ d[1:]), 6)
        out.append(row)

    for label, hi, lo, net, target, _ in POINTS:
        if target:
            pair(label, net, hi, target[0])
            pair(label, "GND", lo, target[1])
    pair("U1_drop", "GND", "C2.2", "C4.2")
    table(ROOT / "probe-offsets.csv", out, save)
    return out


def verify(save, mesh):
    b, pads = locations(
        (BASE / "c48/assembly.html").read_text(), BASE / "c46/power/power.kicad_pcb" if mesh else None
    )
    out = offsets(save, mesh)
    card = ROOT / "cold-probes.svg"
    svg = drawing(b, pads)
    if save:
        card.write_text(svg)
    assert card.read_text() == svg
    assert b["parts"]["R15"]["value"] == "1.30k 0.1%"
    gains = [round(1.3 * r * g, 3) for r, g in [(0.998, 165), (1, 182), (1.002, 200)]]
    interval = [round(500 / g, 4) for g in gains[::-2]]
    assert interval[0] < 2.252 < interval[1]
    return dict(
        dc_pairs=len(out),
        ILM_example_mV_per_A=gains,
        illustrative_A_at_500mV=interval,
        R15_loading_ppm_at_10Mohm=round(1e6 * 1300 / (1e7 + 1300), 2),
    )


def drawing(b, pads):
    s, text, line, rect, _ = sheet("AFX-1000C C49 • Cold RUN reference pairs")
    text(11, 14, "AFX-1000C    /    C49 HOME NZ    •    W POWER", 3.5, GREEN, True)
    text(199, 14, "ENGINEERING HOLD", 3.5, AMBER, True, "end")
    text(11, 25, "Cold start   /   Sense pairs", 6.6, INK, True)
    text(
        11, 33, "Component side   •   94 × 58 mm   •   Pad centres in mm from top left   •   X right, Y down"
    )
    sc = 1.9

    def pos(x, y):
        return 15.7 + sc * x, 38 + sc * y

    rect(15.7, 38, 94 * sc, 58 * sc, INK)

    def drawpad(x, y, w, h, fill, col="none"):
        rect(*pos(x - w / 2, y - h / 2), sc * w, sc * h, fill, col)

    for part in b["parts"].values():
        for pin, x, y, w, h, net in part["pads"]:
            drawpad(x, y, w, h, "#496474")
    plus, minus, stop = "#ffe07a", "#81eae0", "#ff9868"
    for label, hi, lo, net, target, (x, y) in POINTS:
        danger = label == "ILM"
        for name, fill in [(hi, stop if danger else plus), (lo, minus)]:
            ref, pin = name.split(".")
            ((_, a, c, w, h, _),) = [p for p in b["parts"][ref]["pads"] if p[0] == pin]
            drawpad(a, c, w, h, fill, INK)
        a, c = pos(*pads[hi][:2])
        right = x > a
        caption = hi.split(".")[0] + "   " + (label if not danger else "KEEP CLEAR")
        size = 3.1
        width = len(caption) * 2.32 + 3
        start = x if right else x - width
        color = stop if danger else plus
        line([(a, c), (a + (6 if right else -6), y), (x, y)], color, 0.48)
        rect(start, y - 3.5, width, 7, INK, color)
        text(start + width / 2, y + 1.05, caption, size, color, True, "middle")
    text(15.7, 155, "■  Signal", 3.25, INK, True)
    rect(15.7, 152.4, 2.8, 2.8, plus, INK)
    rect(45, 152.4, 2.8, 2.8, minus, INK)
    text(50, 155, "Local return", 3.25, INK, True)
    rect(86, 152.4, 2.8, 2.8, stop, INK)
    text(91, 155, "ILM exclusion", 3.25, AMBER, True)
    text(194, 155, "Locator only   /   1.9×", 3.2, INK, False, "end")
    rect(11, 161, 188, 9, GREEN)
    columns = [14, 47, 68, 101, 122, 158]
    for x, title in zip(
        columns, ["Channel", "Signal", "X  /  Y", "Return", "X  /  Y", "Target"], strict=True
    ):
        text(x, 167, title, 3.2, "white", True)
    for i, (label, hi, lo, net, target, _) in enumerate(POINTS):
        y = 170 + 9 * i
        if i % 2 == 0:
            rect(11, y, 188, 9, "#fff0e4" if label == "ILM" else PALE)

        def coord(name):
            a, c, _ = pads[name]
            return f"{a:.2f} / {c:.2f}"

        detail = {"RUN": "Trigger", "INSERT5": "At header", "ILM": "Keep clear"}.get(label)
        fields = [label, hi, coord(hi), lo, coord(lo), detail or " − ".join(target)]
        for j, (x, t) in enumerate(zip(columns, fields, strict=True)):
            text(x, y + 5.9, t, 3, AMBER if label == "ILM" else INK, j in (0, 1, 3))
    text(11, 243, "Fixture review   /   No live probing", 4.2, AMBER, True)
    for i, t in enumerate(
        [
            "Identify SW1 and J3 by pin number. The solder side reverses the view. Confirm continuity unpowered.",
            "Keep R15 clear. Probe loading can alter the current limit. Never use a nominal ILM gain for startup.",
            "The capacitor pairs are proxies. Include both copper paths, lead effects and skew in channel errors.",
            "Use isolated differential inputs. Retain the raw RUN edge on the common timebase.",
            "Without calibrated U1 output current, report timing only. Follow c49/COLD.md for the trace format.",
        ]
    ):
        text(11, 251 + 6 * i, t, 3.15)
    line([(11, 281), (199, 281)], GREEN)
    text(11, 287, "W   /   C45B S2 copper    •    C49 population    /    R38 = 100 kΩ", 3, GREEN, True)
    text(199, 287, "REVIEW ONLY", 3, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]) + "\n"
