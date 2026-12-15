"""Quote candidate for a five-copy PCB shop minimum. Requires Shapely 2."""

import csv
import json
from collections import defaultdict
from math import ceil

from panel import CAD, PANELS, build
from shapely import LineString, Polygon, box, get_parts, union_all

from hardware.electronics.common.sexpr import children, first, read_sexpr

MINIMUM = 5
SIZES = {0.6: (68, 69), 1.6: (100, 100)}
# Carrier position in stock, referenced to its minimum X and Y.
SLOTS = {
    "scene": [(4, 4), (36, 4)],
    "vertical": [(4, 19), (20, 19)],
    "pad": [(36, 19)],
    "pad1": [(49, 44)],
    "vertical_top": [(4, 44)],
    "horizontal": [(21, 44)],
    "ring": [(3.6, 3.5)],
    "meter_input": [(3.6, 67.1)],
    "meter_output": [(3.6, 83.9)],
    "settings": [(67, 3.5)],
    "release": [(67, 30.5)],
    "bank": [(86.5, 3.5)],
}

# Solid trim tabs. Keep each bridge on the outside of the part.
# Coordinates are measured along the axis perpendicular to the bridge.
TABS = {
    "scene": [("top", 7), ("top", 21)],
    "horizontal": [("top", 6), ("top", 18)],
    "vertical": [("left", 5.6), ("left", 13.9)],
    "vertical_top": [("left", 5.6), ("left", 13.9)],
    "pad": [("left", 5.1), ("right", 14)],
    "pad1": [("bottom", 4.2), ("bottom", 8.8)],
    "meter_input": [("bottom", 8), ("bottom", 31.5), ("bottom", 55)],
    "meter_output": [("top", 8), ("top", 31.5), ("top", 55)],
    "ring": [("left", 30), ("right", 30), ("top", 29.5), ("bottom", 29.5)],
    "settings": [("left", 8), ("right", 15)],
    "release": [("left", 8), ("right", 15)],
    "bank": [("left", 5.1), ("bottom", 6.5)],
}


def edge(out, poly):
    coords = list(poly.exterior.coords)
    for (x, y), (u, v) in zip(coords, coords[1:]):
        if (round(x, 6), round(y, 6)) == (round(u, 6), round(v, 6)):
            continue
        out.append(
            read_sexpr(
                f'(gr_line (start {x:.6f} {y:.6f}) (end {u:.6f} {v:.6f}) (stroke (width .05) (type default)) (layer "Edge.Cuts"))'
            )
        )


def bridge(p, side, pos):
    x, y, u, v = p.bounds
    if side in ("top", "bottom"):
        station = x + pos
        section = p.intersection(LineString([(station, y - 3), (station, v + 3)]))
        a, b = (y - 3, section.bounds[1] + 1) if side == "top" else (section.bounds[3] - 1, v + 3)
        return box(station - 1.1, a, station + 1.1, b)
    station = y + pos
    section = p.intersection(LineString([(x - 3, station), (u + 3, station)]))
    a, b = (x - 3, section.bounds[0] + 1) if side == "left" else (section.bounds[2] - 1, u + 3)
    return box(a, station - 1.1, b, station + 1.1)


class Lot:
    def __init__(self):
        self.labels = defaultdict(list)
        self.used = defaultdict(list)
        self.slots = defaultdict(list)
        self.carriers = defaultdict(list)

    def take(self, inst, index):
        name = inst["design"]
        self.used[name].append(inst)
        return index < len(SLOTS[name])

    def slot(self, name, index):
        return SLOTS[name][index]

    def outline(self, out, board, name, dx, dy):
        th = float(first(first(board, "general"), "thickness")[1])
        p = Polygon(
            [
                (float(first(l, "start")[1]) + dx, float(first(l, "start")[2]) + dy)
                for l in children(board, "gr_line")
            ]
        )
        assert p.is_valid
        self.carriers[th].append(p)
        self.labels[th].append((name, len(self.used[name]) - 1))
        # Keep the ring bore as its own original Edge.Cuts circle.
        outer = Polygon(p.buffer(1.25, quad_segs=6).exterior)
        bridges = union_all([bridge(p, *tab) for tab in TABS[name]])
        slots = list(get_parts(outer.difference(p).difference(bridges)))
        assert len(slots) == len(TABS[name]), (name, len(slots))
        for cut in slots:
            assert not cut.interiors and cut.is_valid
            self.slots[th].append(cut)
            edge(out, cut)

    def finish(self, arrays):
        for th, out in arrays.items():
            w, h = SIZES[th]
            stock = box(100, 50, 100 + w, 50 + h)
            edge(out, stock)
            voids = union_all(self.slots[th])
            assert len(self.slots[th]) == len(list(get_parts(voids)))
            panel = stock.difference(voids)
            assert panel.geom_type == "Polygon" and panel.is_valid
            assert stock.boundary.distance(voids) > 1.5
            for p in self.carriers[th]:
                assert p.difference(panel).area < 1e-6
            print(th, w, h, len(self.slots[th]), "cuts")
        self.schedule()
        self.drawing()

    def drawing(self):
        svg = [
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 196 135" width="1176" height="810" font-family="DejaVu Sans, sans-serif">',
            '<rect width="196" height="135" fill="#f3f6f6"/>',
            '<text x="8" y="10" fill="#152c37" font-size="5" font-weight="bold">AFX-1000C   /   Control carriers</text>',
            '<text x="188" y="10" fill="#405768" font-size="3" text-anchor="end">C03   •   QUOTE ONLY   /   5 COPIES EACH</text>',
        ]
        for th, left in [(0.6, 8), (1.6, 88)]:
            w, h = SIZES[th]
            svg.append(
                f'<text x="{left}" y="19" font-size="3.4" fill="#263f4f">{th} mm   /   {w} × {h} mm</text>'
            )
            svg.append(
                f'<g transform="translate({left - 100} -27)"><rect x="100" y="50" width="{w}" height="{h}" fill="#86b4b0"/>'
            )
            for cut in self.slots[th]:
                pts = " ".join(f"{x:.3f},{y:.3f}" for x, y in cut.exterior.coords)
                svg.append(f'<polygon points="{pts}" fill="#f3f6f6"/>')
            for p, (name, idx) in zip(self.carriers[th], self.labels[th], strict=True):
                pts = " ".join(f"{x:.3f},{y:.3f}" for x, y in p.exterior.coords)
                svg.append(f'<polygon points="{pts}" fill="#123b45"/>')
                x, y = p.centroid.coords[0]
                label = name.replace("_", " ") + (f" {idx + 1}" if len(SLOTS[name]) > 1 else "")
                if name in ("scene", "horizontal"):
                    y -= 3.1
                elif name.startswith("vertical") or name == "pad":
                    x += 1.45
                elif name == "bank":
                    x -= 0.9
                    y += 0.9
                angle = -90 if name.startswith("vertical") or name == "pad" else 0
                size = 1.85 if th == 0.6 or name == "bank" else 2.65
                svg.append(
                    f'<text transform="translate({x} {y}) rotate({angle})" y=".8" text-anchor="middle" font-size="{size}" fill="white">{label}</text>'
                )
            svg.append("</g>")
        for n, line in enumerate(
            [
                "Dark areas show carrier envelopes.",
                "Light green shows stock and trim tabs.",
                "White gaps show routed slots.",
                "Bores and copper omitted.",
            ]
        ):
            svg.append(f'<text x="8" y="{101 + n * 5}" fill="#263f4f" font-size="2.9">{line}</text>')
        svg.append(
            '<text x="8" y="130" font-size="3" fill="#405768">12 designs   /   70 carriers supplied   /   34 installed   /   Trim flush to original profiles</text></svg>'
        )
        (PANELS / "lot.svg").write_text("\n".join(svg) + "\n")

    def schedule(self):
        manifest = json.loads((CAD / "panel_electrical/assembly-manifest.json").read_text())
        pins = {(c["ref"], p["number"]): p["net"] for c in manifest["components"] for p in c["pins"]}
        rows = []
        mapping = {}
        for name, instances in self.used.items():
            count = len(SLOTS[name])
            assert count == ceil(len(instances) / MINIMUM)
            for i, inst in enumerate(instances):
                donor = instances[i % count]
                assert inst["pcb"] == donor["pcb"]
                assert inst["ref_map"].keys() == donor["ref_map"].keys()
                for ref, actual in inst["ref_map"].items():
                    wire = inst["external_ports"].get(ref, "")
                    if wire:
                        assert pins[actual, "1"] == wire
                    mapping[inst["instance"], ref] = actual
                    rows.append(
                        (
                            name,
                            i // count + 1,
                            donor["instance"],
                            inst["instance"],
                            donor["ref_map"][ref],
                            actual,
                            wire,
                        )
                    )
        channels = []
        for n in range(96):
            ch = manifest["channels"][str(n)]
            position = ch["instance"]
            if position.startswith("DIGIT"):
                installed = f"DS{1 + int(position[5:])}"
                pin = ch["pad"]
            else:
                local, pin = ch["pad"].split(".")
                installed = mapping[position, local]
            assert pins[installed, pin] == ch["net"] == f"D_LED__LED_{n:02d}"
            channels.append((n, position, installed, pin, ch["net"]))
        with (PANELS / "lot-channels.csv").open("w") as f:
            csv.writer(f, lineterminator="\n").writerows(
                [["channel", "installed_at", "installed_ref", "pin", "net"], *channels]
            )
        assert len({r[5] for r in rows}) == len(rows) == 290
        assert len({r[3] for r in rows}) == 34
        with (PANELS / "lot-pick.csv").open("w") as f:
            csv.writer(f, lineterminator="\n").writerows(
                [
                    [
                        "design",
                        "copy",
                        "panel_position",
                        "installed_at",
                        "panel_ref",
                        "installed_ref",
                        "wire_net",
                    ],
                    *rows,
                ]
            )


if __name__ == "__main__":
    build(Lot())
