"""Read the C48B KiCad 9 review plots. Check nominal geometry, not supplier tolerances."""

import csv
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from shapely import LineString, MultiPoint, Point, Polygon, STRtree, box, get_parts, union_all
from shapely.affinity import translate

JOBS = {"P": "factory-163/panel", "A": "insert/insert", "W": "power"}


def aperture(plot, kind, dims):
    if kind == "FreePoly0":
        assert dims == [0.0]
        n, coords = re.search(r"%AMFreePoly0\*\s*4,1,(\d+),([\s\d,.-]+),\$1\*%", plot).groups()
        v = list(map(float, coords.split(",")))
        assert len(v) == 2 * (int(n) + 1)
        return Polygon(zip(v[::2], v[1::2]))
    if kind == "RoundRect":
        r, *v, zero = dims
        assert zero == 0
        assert len(v) == 8 and r > 0, dims
        return MultiPoint(list(zip(v[::2], v[1::2]))).convex_hull.buffer(r, quad_segs=64)
    if kind == "C":
        return Point(0, 0).buffer(dims[0] / 2, quad_segs=64)
    x, y = dims
    if kind == "R":
        return box(-x / 2, -y / 2, x / 2, y / 2)
    assert kind == "O"
    d = min(x, y)
    return LineString([((x - d) / 2, (y - d) / 2), ((d - x) / 2, (d - y) / 2)]).buffer(d / 2, quad_segs=64)


def flashes(plot):
    assert "%FSLAX46Y46*%" in plot and "%MOMM*%" in plot and "%LPC" not in plot
    assert "G36*" not in plot and "D01*" not in plot and "%SR" not in plot
    shapes = {}
    ref = None
    data = []
    for s in plot.splitlines():
        if s.startswith("%ADD"):
            code, kind, values = re.fullmatch(r"%ADD(\d+)(\w+),(.+)\*%", s).groups()
            shapes[code] = aperture(plot, kind, list(map(float, values.split("X"))))
        elif s.startswith("%TO.C,"):
            ref = s[6:-2]
        elif s == "%TD*%":
            ref = None
        elif s.startswith("D"):
            shape = shapes[s[1:-1]]
        elif s.endswith("D03*"):
            x, y = re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", s).groups()
            assert ref and shape.is_valid and shape.area > 0
            data.append((ref, translate(shape, int(x) / 1e6, int(y) / 1e6)))
    assert len(data) == plot.count("D03*")
    return data


def holes(drill, plated=True):
    assert "METRIC" in drill and (("ViaDrill\nT1C0.300" in drill) == plated)
    tools = {code: float(d) for code, d in re.findall(r"^T(\d+)C([\d.]+)", drill, re.M)}
    data = []
    for s in drill.split("%\nG90\n")[1].splitlines():
        if s.startswith("T"):
            tool = s[1:]
        elif s.startswith(("X", "G00X", "G01X")):
            x, y = map(float, re.fullmatch(r"(?:G0[01])?X(-?[.\d]+)Y(-?[.\d]+)", s).groups())
            if s.startswith("G00"):
                start = (x, y)
                continue
            g = LineString([start, (x, y)]) if s.startswith("G01") else Point(x, y)
            data.append((tool, g, tools[tool] / 2))
        else:
            assert s in ("M15", "M16", "M30", "G05")
    return data


def web(data):
    tree = STRtree([g for ref, g in data])
    return min(
        (round(g.distance(data[j][1]), 5), ref, data[j][0], round(g.centroid.x, 4), round(g.centroid.y, 4))
        for i, (ref, g) in enumerate(data)
        for j in tree.query(g, predicate="dwithin", distance=1.5)
        if i < j
    )


def setback(data, drills):
    tree = STRtree([g for ref, g in data])
    return min(
        (round(g.distance(data[j][1]) - r, 5), data[j][0], round(g.centroid.x, 4), round(g.centroid.y, 4))
        for _, g, r in drills
        for j in tree.query(g, predicate="dwithin", distance=4.0)
    )


def openings(data):
    groups = {}
    for ref, g in data:
        groups.setdefault(ref, []).append(g)
    return [(r, p) for r, shapes in groups.items() for p in get_parts(union_all(shapes))]


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def assignments(base, board, paste, out, name):
    if board == "P":
        folder = out / "factory-163"
        bom = [r for row in table(folder / "assembly-bom.csv") for r in row["Designator"].split(",")]
        poses = [row["Designator"] for row in table(folder / "positions.csv")]
        exclude = {f"E{i}" for i in range(1, 9)}
    else:
        folder = base / ("c47" if board == "A" else "c46")
        bom = []
        for row in table(folder / (name + "-bom.csv")):
            parts = row["refs"].split()
            assert int(row["qty_per_board"]) == len(parts)
            bom.extend(parts)
        positions = table(folder / (name + "-positions.csv"))
        counts = Counter(r for r, g in paste)
        assert all(counts[r["ref"]] == int(r["paste_flashes"]) for r in positions)
        poses = [r["ref"] for r in positions]
        exclude = set()
    smt = set(r for r, g in paste)
    assert Counter(bom) == Counter(poses) == Counter(smt)
    path = out / "insert" if board == "A" else out
    orientation = {r["ref"]: r for r in table(path / (name + "-orientation.csv"))}
    manual = [r for r in table(base / "c48/non-smt.csv") if r["board"] == board]
    assert Counter([r["ref"] for r in manual] + bom + list(exclude)) == Counter(orientation.keys())
    for row in manual:
        pose = orientation[row["ref"]]
        assert (pose["side"], pose["marked_pad"]) == (row["side"], row["marked_pad"])
        for key in ("pad_x", "pad_y"):
            assert abs(float(pose[key]) - float(row[key + "_mm"])) < 1e-5
    return len(smt), len(manual)


def switch_artwork(copper, mask, paste, folder):
    """Verify the RS6647WA-LF pattern against the three X2 plots and placement centres."""
    keys = {f"S{i}": i for i in range(1, 30)}
    expected = {}
    for row in table(folder / "positions.csv"):
        r = row["Designator"]
        if r not in keys:
            continue
        x, y = [round(float(row[f"Mid {a}"].removesuffix("mm")) * 1e6) for a in "XY"]
        for pin, dy, net in [(1, 2250000, f"/K{keys[r] - 1:02}"), (2, -2250000, "/GND")]:
            for dx in (-4500000, 4500000):
                expected[r, x + dx, y + dy] = (str(pin), net)
    assert len(expected) == 116
    for layer in [mask, paste]:
        seen = set()
        for ref, g in layer:
            if ref not in keys:
                continue
            x, y = g.centroid.coords[0]
            assert g.symmetric_difference(box(x - 0.5, y - 0.5, x + 0.5, y + 0.5)).area < 1e-8
            point = (ref, round(x * 1e6), round(y * 1e6))
            assert point not in seen
            seen.add(point)
        assert seen == set(expected)
    codes = set(re.findall(r"^%ADD(\d+)R,1\.000000X1\.000000\*%$", copper, re.M))
    seen = {}
    active = pad = net = None
    for s in copper.splitlines():
        if s.startswith("D"):
            active = s[1:-1]
        elif s.startswith("%TO.P,"):
            pad = s[6:-2].split(",")
            net = None
        elif s.startswith("%TO.N,"):
            net = s[6:-2]
        elif s == "%TD*%":
            pad = net = None
        elif s.endswith("D03*") and pad and pad[0] in keys:
            assert active in codes and len(pad) == 2
            x, y = map(int, re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", s).groups())
            point = pad[0], x, y
            assert point not in seen
            seen[point] = (pad[1], net)
    assert seen == expected
    return dict(lands=len(seen), side_mm=1, inner_span_mm=8, outer_span_mm=10, row_pitch_mm=4.5)


def analyse(out, base=Path(__file__).resolve().parents[1]):
    summary = {}
    for board, path in JOBS.items():
        name = path.split("/")[-1]
        with ZipFile(out / (path + "-plots-REVIEW.zip")) as z:

            def read(key):
                return z.read(name + "-" + key).decode()

            front = flashes(read("F_Mask.gbr"))
            back = flashes(read("B_Mask.gbr"))
            paste = flashes(read("F_Paste.gbr"))
            if name + "-B_Paste.gbr" in z.namelist():
                assert not flashes(read("B_Paste.gbr"))
            if board == "P":
                switches = switch_artwork(read("F_Cu.gbr"), front, paste, out / "factory-163")
            pth = holes(read("PTH.drl"))
            vias = [d for d in pth if d[0] == "1"]
            drills = pth + holes(read("NPTH.drl"), False)
        smt, hand = assignments(base, board, paste, out, name)
        merged, mask, reverse = map(openings, (paste, front, back))
        # Each RPW corner uses two overlapping Gerber flashes for a single L-shaped cut.
        overlap = Counter({"U1": 4}) if board == "W" else Counter()
        for layer, physical in [(paste, merged), (front, mask), (back, reverse)]:
            assert Counter(r for r, g in layer) - Counter(r for r, g in physical) == (
                Counter() if layer is back else overlap
            )
        for r, g in merged:
            assert any(ref == r and m.buffer(0.0001).covers(g) for ref, m in mask), (board, r)
        webs = [web(layer)[0] for layer in (mask, reverse, merged)]
        clear = [setback(layer, vias)[0] for layer in (mask, reverse)]
        paste_gap = setback(merged, drills)
        assert min(webs) >= 0.199 and min(*clear, paste_gap[0]) > 0.17
        ratios = {}
        for microns in [100, 120, 125]:
            values = [(g.area / (g.length * microns / 1000), r) for r, g in merged]
            ratios[str(microns)] = dict(
                minimum=round(min(values)[0], 4), below_066=dict(Counter(r for a, r in values if a < 0.66))
            )
        assert not ratios["100"]["below_066"]
        if board == "W":
            assert ratios["120"]["below_066"] == {"U4": 4}
        summary[board] = dict(
            smt=smt,
            manual=hand,
            vias=len(vias),
            paste_flashes=len(paste),
            stencil_cuts=len(merged),
            web_front_back_paste_mm=webs,
            via_wall_to_mask_front_back_mm=clear,
            nearest_drill_to_paste_mm=paste_gap[0],
            near_ref=paste_gap[1],
            drill_xy_mm=list(paste_gap[2:]),
            area_ratio_by_foil_um=ratios,
        )
    summary["P"]["pushbuttons"] = switches
    return summary


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    base = Path(__file__).resolve().parents[1]
    answer = analyse(base / "review")
    assert answer == json.loads((base / "c48/checks.json").read_text())["fabrication"]
    print(json.dumps(answer, indent=2))
