"""Cord-routing stand-ins from the C46 board map. Dimensions in case coordinates."""

import json
import math
from pathlib import Path

import manifold3d as m
import numpy as np
import trimesh
from c20_fit import M, box, clear, mesh, overlap, tray
from c46_trial import diagram
from verify_c42_fit import ORIGINS, locations

ROOT = Path(__file__).resolve().parent / "c46"
SPLIT = 168
# Columns reserve assembly space, including stand-off. They are not CAD
# libraries for the purchased parts. Heights are measured above the PCB.
CANS = {"C500", "C413", "C414", "C433", "C434", "C51", "C54"}
TAILS = ("J_IN1", "J_IN2", "J_OUT1", "J_OUT2", "J24", "J_BP2", "J_AUD1", "J_PWR1", "J_BYP1")
CONNECTORS = {"W": ("SW1", "J4", "J3", "J24"), "A": TAILS, "P": ("J2", "J4", "J5", "J6", "A1")}


def cyl(x, y, d, z0, z1):
    return M.cylinder(z1 - z0, d / 2, quality=64).translate((x, y, z0))


def shapes(boards):
    p = m.CrossSection([np.array(locations("panel"), dtype="float64")]).extrude(1.6)
    assert p.volume() > 0
    stock = {"P": p, "A": box(222, 322, 33, 133, 0, 1.6), "W": box(12, 106, 2.7, 60.7, 0, 1.6)}
    obstacles = []
    columns = []

    def centre(key, ref):
        pins = boards[key]["parts"][ref]["pads"]
        return [
            ORIGINS[key][i] + (max(p[i + 1] for p in pins) + min(p[i + 1] for p in pins)) / 2
            for i in range(2)
        ]

    def obstacle(key, ref, w, h, depth=None, shift=0, dy=0):
        x, y = centre(key, ref)
        x += shift
        y += dy
        obj = (
            box(x - w / 2, x + w / 2, y - depth / 2, y + depth / 2, 1.6, 1.6 + h)
            if depth
            else cyl(x, y, w, 1.6, 1.6 + h)
        )
        for other in obstacles:
            clear(obj, other, ref)
        obstacles.append(obj)
        columns.append((key, ref, x, y, w, depth))
        stock[key] += obj

    for ref in sorted(CANS):
        obstacle("A", ref, 6.8, 12.5)
    obstacle("A", "K1", 10.4, 13, 21)
    obstacle("A", "K3", 6.5, 6, 10.5)
    # Shift the cans toward their nearest neighbours. A1 is a keep-out
    # ending at W-local X81.5, leaving 1.75 mm at the C7 gauge.
    obstacle("W", "C7", 5.5, 12, shift=-0.25)
    obstacle("W", "C8", 10.5, 16, shift=0.25, dy=0.25)
    obstacle("W", "A1", 19, 16, 17, -8)
    assert centre("W", "J24") == [102, 46.7]
    assert centre("W", "C8") == [92.5, 38.7]
    assert centre("W", "C7") == [98.25, 21.7]
    return stock, columns


def export(solid, path):
    # Case axes use +Y toward the DJ. Mirror so that the socket edge
    # appears at the top of a slicer's top view. Store each STL at Z=0.
    obj = solid.mirror((0, 1, 0))
    x, y, z, *_ = obj.bounding_box()
    raw = obj.translate((-x, -y, -z)).to_mesh()
    trimesh.Trimesh(raw.vert_properties[:, :3], raw.tri_verts, process=False).export(path)
    actual = mesh(path).translate((x, y, z)).mirror((0, 1, 0))
    assert abs(solid.volume() - actual.volume()) < 0.1
    return actual


def generate(folder, mounts, model=ROOT):
    data = (model / "assembly.html").read_text().split("const boards=")[1]
    boards = dict(zip("AWP", json.JSONDecoder().raw_decode(data)[0], strict=True))
    stock, columns = shapes(boards)
    holes = []
    for k, refs in CONNECTORS.items():
        for ref in refs:
            for n, x, y, *_ in boards[k]["parts"][ref]["pads"]:
                x += ORIGINS[k][0]
                y += ORIGINS[k][1]
                d = 1.2 if ref == "SW1" else 1.4
                holes.append((k, ref, n, x, y, d))
                stock[k] -= cyl(x, y, d, -0.1, 2)
                if n == "1":
                    # W and A are read from above, P from its exposed back.
                    a, b = (-0.1, 0.4) if k == "P" else (1.2, 1.7)
                    stock[k] -= cyl(x, y, 1.9, a, b)
    for r in mounts:
        k = r["board"]
        if k == "case":
            continue
        x, y = map(float, (r["x"], r["y"]))
        holes.append((k, "M3", "", x, y, 3.2))
        stock[k] -= cyl(x, y, 3.2, -0.1, 2)
    left = box(0, SPLIT, 0, 157, -1, 2)
    plates = {
        "trialA": stock["A"],
        "trialW": stock["W"],
        "trialPL": stock["P"] ^ left,
        "trialPR": stock["P"] - left,
    }
    print_rows = []
    actual = {}
    for name, solid in plates.items():
        result = export(solid, folder / (name + ".stl"))
        actual[name] = result
        x, y, z, X, Y, Z = result.bounding_box()
        assert abs(z) < 1e-5 and X - x <= 186.001 and Y - y <= 157.001
        print_rows.append(
            dict(
                name=name,
                trial=1,
                additional=0,
                installed=0,
                x_mm=round(X - x, 2),
                y_mm=round(Y - y, 2),
                z_mm=round(Z - z, 2),
                solid_g_total=round(result.volume() * 0.00124, 2),
            )
        )
    assert len(holes) == 123
    for k, ref, n, x, y, d in holes:
        name = "trial" + k + (("L" if x < SPLIT else "R") if k == "P" else "")
        obj = actual[name]
        clear(obj, cyl(x, y, d - 0.02, -0.01, 1.61), (ref, n))
        rim = cyl(x, y, d + 0.34, 0.5, 1.1) - cyl(x, y, d + 0.04, 0.4, 1.2)
        assert (rim - obj).volume() < 1e-4, (k, ref, n, "missing wall")
        if n == "1":
            z = 0.1 if k == "P" else 1.3
            clear(obj, cyl(x, y, 1.86, z, z + 0.15), (k, ref, n, "pin 1"))
    p = actual["trialPL"] + actual["trialPR"]
    assert abs(p.volume() - stock["P"].volume()) < 0.1
    return print_rows, actual, len(holes), diagram(holes, columns, SPLIT)


def fit_blanks(folder, mounts, model=ROOT):
    print_rows, models, checks, drawing = generate(folder, mounts, model)
    for side, board in (("L", "W"), ("R", "A")):
        base = tray(folder / ("base" + side + ".stl"))
        lid = tray(folder / ("lid" + side + ".stl")).translate((0, 0, 31))
        lower = models["trial" + board].translate((0, 0, 6.4))
        clear(base, lower, board)
        clear(lid, lower, board)
        for half in ("trialPL", "trialPR"):
            panel = models[half].translate((0, 0, 29.4))
            clear(base, panel, half)
            clear(lid, panel, half)
            clear(lower, panel.translate((0, 0, -2.5)), half)
        for r in mounts:
            if r["board"] == "case":
                continue
            x, y = map(float, (r["x"], r["y"]))
            z = 26.9 if r["board"] == "P" else 8
            clear(lower, cyl(x, y, 6, z, z + 2.5), ("screw", x, y))
    # The limiting can and PH harness are envelopes, not measurements.
    # Bound the 6 x 9 plug with 0.25 mm additional travel on each edge.
    # Keep the same allowance on each axis for the maximum diameter can.
    plug = box(86.75, 93.25, 39.25, 48.75, 1.6, 19.6).translate((12, 2.7, 0))
    w = models["trialW"]
    clear(w, plug, "PH3 to C8")
    gap = math.hypot(86.75 - 80.75, 39.25 - 36.25) - 5.25
    assert gap >= 1.4 and overlap(w, plug.translate((-2, 0, 0))) > 0.1
    # Verify the exported gauge itself, including both limiting can positions.
    clear(w, plug.translate((-1.4 * 2 / math.sqrt(5), -1.4 / math.sqrt(5), 0)), "C8 reserve")
    clear(w, box(93.51, 95.24, 21, 22, 2, 12), "C7 reserve")
    # A straight unplug stroke with the lid removed must clear H4 and its tool.
    lifted = box(86.75, 93.25, 39.25, 48.75, 8, 65).translate((12, 2.7, 0))
    clear(tray(folder / "baseL.stl"), lifted, "PH removal")
    clear(lifted, cyl(102, 56.7, 8, 8, 70), "H4 tool")
    clear(lifted, box(88.4, 97.6, 46.5, 50.9, 8, 11), "R7 envelope")
    return (
        print_rows,
        drawing,
        dict(
            holes=checks,
            split_x_mm=SPLIT,
            minimum_J24_can_gap_mm=round(gap, 3),
            J24_outer_limits_W_mm=[86.75, 93.25, 39.25, 48.75],
            H4_driver_diameter_mm=8,
            maximum_J24_height_mm=18,
            minimum_panel_tail_gap_mm=0.9,
            minimum_C7_gap_mm=1.75,
        ),
    )
