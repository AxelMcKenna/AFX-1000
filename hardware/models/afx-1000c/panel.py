"""Two translation-only arrays for board-shop review. No breakaway tabs yet."""

import csv
import json
from collections import defaultdict
from copy import deepcopy
from itertools import combinations

from design import HERE, HW

from hardware.electronics.common.sexpr import a, children, first, read_sexpr, sexpr

CAD = HW / "cad/two_board_controls_04"
PANELS = HERE / "panels"
SOURCES = [CAD] + [CAD / (s + "_follow_on") for s in ["button", "led", "ring"]]


def slot(name, i):
    if name in ("scene", "horizontal"):
        n = i + (10 if name == "horizontal" else 0)
        return 30 * (n % 3), 12.5 * (n // 3)
    if name.startswith("vertical") or name.startswith("pad"):
        n = i + {"vertical": 0, "vertical_top": 8, "pad": 9, "pad1": 12}[name]
        return 13.9 * (n % 7), 50 + 22.5 * (n // 7)
    if name == "bank":
        return 62 + 13 * (i % 2), 26 + 13 * (i // 2)
    return {
        "settings": (62, 0),
        "release": (80, 0),
        "meter_input": (0, 62),
        "meter_output": (0, 78),
        "ring": (0, 0),
    }[name]


def build(lot=None):
    prefix = "lot-" if lot else "array-"
    PANELS.mkdir(exist_ok=True)
    arrays = {}
    boxes = defaultdict(list)
    seen = defaultdict(int)
    entries = []
    manifest = json.loads((CAD / "panel_electrical/assembly-manifest.json").read_text())
    assert len(manifest["channels"]) == 96
    for inst in manifest["passive_board_instances"]:
        name = inst["design"]
        board = read_sexpr((CAD / inst["pcb"]).read_text())
        thickness = float(first(first(board, "general"), "thickness")[1])
        if thickness not in arrays:
            arrays[thickness] = (
                [board[0]]
                + deepcopy(
                    [
                        v
                        for v in board[1:]
                        if v[0] in ("version", "generator", "general", "paper", "layers", "setup")
                    ]
                )
                + [[a("net"), 0, ""]]
            )
        out = arrays[thickness]
        pts = [
            list(map(float, first(line, key)[1:3]))
            for line in children(board, "gr_line")
            for key in ("start", "end")
            if first(line, "layer")[1] == "Edge.Cuts"
        ]
        xs, ys = zip(*pts)
        index = seen[name]
        seen[name] += 1
        if lot and not lot.take(inst, index):
            continue
        x, y = (lot.slot if lot else slot)(name, index)
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        boxes[thickness].append((x, y, x + w, y + h))
        dx, dy = 100 + x - min(xs), 50 + y - min(ys)
        entries.append(
            (inst["instance"], thickness, name, round(dx, 6), round(dy, 6), round(w, 4), round(h, 4))
        )
        nets = {}
        for net in children(board, "net"):
            if int(net[1]):
                nets[net[1]] = [len(children(out, "net")), inst["instance"] + "_" + net[2]]
                out.append([a("net"), *nets[net[1]]])
        if lot:
            lot.outline(out, board, name, dx, dy)
        for obj in board[1:]:
            if lot and obj[0] == "gr_line":
                assert first(obj, "layer")[1] == "Edge.Cuts"
                continue
            if obj[0] in ("version", "generator", "general", "paper", "layers", "setup", "net"):
                continue
            assert obj[0] in ("gr_line", "gr_circle", "via", "footprint", "segment")
            for k in ("at", "start", "end", "center"):
                for pt in children(obj, k):
                    pt[1:3] = [float(pt[1]) + dx, float(pt[2]) + dy]
            if obj[0] == "footprint":
                ref = first(obj, "property")
                assert ref[1] == "Reference"
                ref[2] = inst["ref_map"][ref[2]]
            for item in [obj] + children(obj, "pad"):
                for net in children(item, "net"):
                    if int(net[1]):
                        net[1:] = nets[net[1]][: len(net) - 1]
            out.append(obj)
    if lot:
        lot.finish(arrays)
    for th, b in arrays.items():
        for x, y, w, h in boxes[th]:
            assert 0 <= x < w <= 100 and 0 <= y < h <= 100
        for (x, y, r, t), (u, v, s, q) in combinations(boxes[th], 2):
            assert max(u - r, x - s, v - t, y - q) >= 1.99999, (x, y, r, t, u, v, s, q)
        refs = [first(f, "property")[2] for f in children(b, "footprint")]
        assert len(refs) == len(set(refs))
        print(th, len(boxes[th]), len(refs), "footprints")
        stem = prefix + str(round(10 * th)).zfill(2)
        (PANELS / (stem + ".kicad_pcb")).write_text("(kicad_pcb\n" + "\n".join(map(sexpr, b[1:])) + "\n)\n")
        (PANELS / (stem + ".kicad_pro")).write_text("{}\n")
    assert sorted(map(len, boxes.values())) == ([6, 8] if lot else [9, 25])
    lib = ["(fp_lib_table (version 7)"]
    for n, folder in zip(["04", "07", "05", "06"], SOURCES):
        path = folder.relative_to(HW)
        lib.append(
            f'(lib (name "TBH{n}") (type "KiCad") (uri "${{KIPRJMOD}}/../../../{path}/TBH{n}.pretty") (options "") (descr "Panel layouts"))'
        )
    (PANELS / "fp-lib-table").write_text("\n".join(lib + [")"]) + "\n")
    with (PANELS / (prefix + "placement.csv" if lot else "placement.csv")).open("w") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [("instance", "thickness_mm", "design", "dx_mm", "dy_mm", "width_mm", "height_mm"), *entries]
        )


if __name__ == "__main__":
    build()
