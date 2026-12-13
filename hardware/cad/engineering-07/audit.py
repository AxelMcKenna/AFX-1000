"""Compare saved KiCad geometry, shortest reference paths and physical groups."""

import heapq
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
sys.path[:0] = [str(CAD), str(CAD / "power_completion"), str(CAD / "studio"), str(CAD / "engineering-06")]
from verify_routing import pad_groups
from check_feed_changes import outlines
from check_feed_corridors import pad_shape, xy
from check_supply_planes import fill
from codec_check import review
import bends

PINS = {6: [203, 204], 14: [212, 213], 21: [214, 215], 23: [209], 24: [210, 211]}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def route(board, n):
    """Walk centre lines, splitting T joins, through vias and within-pad joins.
    The S06 autorouter sometimes ended within the 0.05 mm routing grid of a vertex.
    Distances include those tiny joins and omit vertical travel.
    """
    src = board.FindFootprintByReference("A_U201").FindPadByNumber(str(n))
    net = src.GetNetname()
    assert not any(z.GetNetname() == net for z in board.Zones())
    tracks = [t for t in board.GetTracks() if t.GetNetname() == net]
    seg = [(t.GetLayer(), xy(t.GetStart()), xy(t.GetEnd())) for t in tracks if not isinstance(t, pcb.PCB_VIA)]
    via = {xy(t.GetPosition()) for t in tracks if isinstance(t, pcb.PCB_VIA)}
    pads = {
        pd.GetParentFootprint().GetReference() + "." + pd.GetNumber(): pd
        for pd in board.GetPads()
        if pd.GetNetname() == net
    }
    pts = {k: xy(pd.GetPosition()) for k, pd in pads.items()}
    graph = defaultdict(dict)

    def edge(a, b):
        graph[a][b] = graph[b][a] = math.dist(a[1], b[1])

    for layer in {l for l, a, c in seg}:
        nodes = (
            via
            | {u for k, u in pts.items() if pads[k].IsOnLayer(layer)}
            | {u for ll, a, c in seg if ll == layer for u in (a, c)}
        )
        for ll, a, c in seg:
            if ll != layer:
                continue
            line = sh.LineString([a, c])
            parts = sorted(
                (u for u in nodes if line.distance(sh.Point(u)) < 0.000003), key=lambda u: math.dist(u, a)
            )
            if n not in PINS:
                # Some inherited traces join in the middle of a segment. Split at
                # the nearest point for endpoint offsets within one grid diagonal.
                for u in nodes:
                    if u in parts:
                        continue
                    point = sh.Point(u)
                    if line.distance(point) <= 0.04:
                        hit = tuple(line.interpolate(line.project(point)).coords[0])
                        parts.append(hit)
                        edge((layer, u), (layer, hit))
                parts.sort(key=lambda u: math.dist(u, a))
            for u, v in zip(parts, parts[1:]):
                edge((layer, u), (layer, v))
        for u in nodes:
            for v in nodes:
                if u != v and math.dist(u, v) <= 0.04:
                    edge((layer, u), (layer, v))
            for k, pad in pads.items():
                if (
                    pad.IsOnLayer(layer)
                    and math.dist(u, pts[k]) < 2
                    and pad_shape(pad).buffer(0.001).covers(sh.Point(u))
                ):
                    edge((layer, u), (layer, pts[k]))
                    edge((layer, pts[k]), (-2, pts[k]))
        for u in via:
            edge((layer, u), (-1, u))
    start = (src.GetLayer(), xy(src.GetPosition()))
    q = [(0, start, [start])]
    found = {}
    while q:
        d, node, path = heapq.heappop(q)
        if node in found:
            continue
        found[node] = d, path
        for v, w in graph[node].items():
            if v not in found:
                heapq.heappush(q, (d + w, v, path + [v]))
    result = {}
    for ref, pt in pts.items():
        if ref.startswith("A_U201."):
            continue
        if (-2, pt) not in found:
            continue
        length, path = found[-2, pt]
        result[ref] = dict(
            planar_mm=round(length, 4),
            via_count=sum(l == -1 for l, u in path),
            layers=[board.GetLayerName(l) if l >= 0 else "via" for l, u in path[:-1]],
            xy_mm=[u for l, u in path[:-1]],
        )
    return result


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    src = CAD / "ess9292_routing/signal/signal_main.kicad_pcb"
    dst = HERE / "signal/signal_main.kicad_pcb"
    a, b = [pcb.LoadBoard(str(f)) for f in (src, dst)]
    assert outlines(a) == outlines(b)
    pa, ga = pad_groups(a)
    pb, gb = pad_groups(b)
    assert ga == gb and {k: v[:3] for k, v in pa.items()} == {k: v[:3] for k, v in pb.items()}
    changed = {v[0] for k, v in pb.items() if v != pa[k]}
    expected = {"A_C" + str(i) for nums in PINS.values() for i in nums} | {"A_R606"}
    assert changed == expected
    checks = {}
    for n in [*PINS, 4, 5, 7, 8, 10, 12, 13, 15, 16, 19, 20, 25, 28, 35]:
        old, new = route(a, n), route(b, n)
        for i in PINS.get(n, []):
            ref = f"A_C{i}.1"
            assert new[ref]["planar_mm"] < old[ref]["planar_mm"]
            assert new[ref]["planar_mm"] <= (4 if n in [6, 14, 21] else 6)
            assert new[ref]["via_count"] <= 1
        checks[n] = {"before": old, "after": new}
    vias = [t for t in b.GetTracks() if isinstance(t, pcb.PCB_VIA)]
    plane = fill(b, "LINK_AGND", pcb.In1_Cu)
    caps = {}
    for ref in sorted(changed):
        f = b.FindFootprintByReference(ref)
        lands = [pad_shape(p) for p in f.Pads()]
        pt = sh.Point(xy(f.GetPosition()))
        local = [t for t in vias if sh.Point(xy(t.GetPosition())).distance(pt) < 7]
        margin = min(
            sh.Point(xy(t.GetPosition())).distance(pad) - t.GetDrillValue() / 2e6
            for t in local
            for pad in lands
        )
        # Preserve the original 0.15 mm drill gap at A_R606. Require 0.20 mm at relocated capacitors.
        assert round(margin, 6) >= (0.15 if ref == "A_R606" else 0.20), (ref, margin)
        if ref == "A_R606":
            continue
        g = f.FindPadByNumber("2")
        assert g.GetNetname() == "LINK_AGND"
        returns = [
            xy(t.GetPosition())
            for t in local
            if t.GetNetname() == "LINK_AGND" and plane.covers(sh.Point(xy(t.GetPosition())))
        ]
        nearest = min(math.dist(xy(g.GetPosition()), q) for q in returns)
        assert nearest < 2, (ref, nearest)
        caps[ref] = dict(
            ground_pad_to_nearest_In1_via_mm=round(nearest, 4), minimum_land_to_drill_mm=round(margin, 4)
        )
    # Audit actual via bores against every numbered land on either face.
    lands = [p for p in b.GetPads() if p.GetNumber()]
    shapes = [pad_shape(p) for p in lands]
    tree = sh.STRtree(shapes)
    hits = defaultdict(int)
    for via in vias:
        point = sh.Point(xy(via.GetPosition()))
        for i in tree.query(point, predicate="dwithin", distance=via.GetDrillValue() / 2e6):
            p = lands[i]
            hits[p.GetParentFootprint().GetReference() + "." + p.GetNumber()] += 1
    assert hits == {"A_U201.49": 9, "D_U3001.33": 6, "D_U3002.33": 4, "D_U3003.33": 7, "D_U3004.33": 4}, hits
    angles = bends.inspect(dst)
    assert not angles["exposed"]
    planes = review(dst)
    assert len(planes["ground_vias_under_body"]) == 9 and not planes["other_vias_under_body"]
    data = dict(
        before_sha256=digest(src),
        after_sha256=digest(dst),
        land_bores=dict(sorted(hits.items())),
        unchanged_groups=len(set(gb.values())),
        netted_pads=len(pb),
        changed=sorted(changed),
        capacitors=caps,
        paths=checks,
        planes=planes,
        turns=angles,
    )
    (HERE / "audit.json").write_text(json.dumps(data, indent=1) + "\n")


if __name__ == "__main__":
    main()
