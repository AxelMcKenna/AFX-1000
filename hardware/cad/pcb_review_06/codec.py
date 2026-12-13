"""S06 planar comparison against the ES9292PRO v0.1 layout guidance on p. 179."""

import json
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import pcbnew as pcb
import shapely as sh
from shapely.ops import nearest_points

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "engineering-06"

DIGITAL = (
    "LINK_ADC_DATA",
    "LINK_DAC_DATA",
    "LINK_BCLK",
    "LINK_WS",
    "/D_PROCESSOR/DAC_DATA_SRC",
    "/A_CODEC/ADC_DATA_SRC",
    "/A_CODEC/BCLK_SRC",
    "/A_CODEC/WS_SRC",
    "/A_CODEC/MCLK",
    "/A_CODEC/MCLK_SRC",
)
ANALOG = (
    "A__DAC_LP",
    "A__DAC_LN",
    "A__DAC_RP",
    "A__DAC_RN",
    "A__PRE_OUT_L",
    "A__PRE_OUT_R",
    "A__PROC_OUT_L",
    "A__PROC_OUT_R",
    "A__RECV_L",
    "A__RECV_R",
    "/A_BYPASS/OUT_L",
    "/A_BYPASS/OUT_R",
)


def screen():
    path = SOURCE / "signal/signal_main.kicad_pcb"
    digest = sha256(path.read_bytes()).hexdigest()
    assert json.loads((SOURCE / "pair.json").read_text())["signal"]["sha256"] == digest
    board = pcb.LoadBoard(str(path))
    assert not board.FindFootprintByReference("A_U201")
    return projected_crossings(board, digest)


def projected_crossings(board, digest):
    """Use the same net classes and coverage test on a separately loaded layout."""
    sys.path.insert(0, str(HERE.parent / "power_completion"))
    from check_feed_corridors import pad_shape, xy
    from check_supply_planes import fill

    layers = list(board.GetEnabledLayers().CuStack())
    geometry = defaultdict(list)

    def include(n):
        return n in DIGITAL or n in ANALOG or n.startswith(("/A_DAC/", "/A_OUTPUT/"))

    for t in board.GetTracks():
        n = t.GetNetname()
        if not include(n):
            continue
        if isinstance(t, pcb.PCB_ARC):
            raise ValueError("Arc copper requires a curved-path check")
        if isinstance(t, pcb.PCB_VIA):
            g = sh.Point(xy(t.GetPosition())).buffer(t.GetWidth(pcb.F_Cu) / 2e6, quad_segs=48)
            geometry[n, "through"].append(g)
        else:
            g = sh.LineString([xy(t.GetStart()), xy(t.GetEnd())])
            geometry[n, t.GetLayerName()].append(g.buffer(t.GetWidth() / 2e6, quad_segs=48))
    for pad in board.GetPads():
        n = pad.GetNetname()
        if include(n):
            side = "through" if pad.GetDrillSize().x else pad.GetLayerName()
            geometry[n, side].append(pad_shape(pad))
    for z in board.Zones():
        if not z.GetIsRuleArea() and include(z.GetNetname()):
            raise ValueError("Include additional signal zone geometry")
    pieces = {key: sh.union_all(v) for key, v in geometry.items()}
    names = {n for n, l in pieces}
    assert set(DIGITAL + ANALOG) <= names
    ground = {
        board.GetLayerName(l): fill(board, "LINK_AGND", l)
        for l in [pcb.In1_Cu, pcb.In4_Cu, pcb.In6_Cu, pcb.B_Cu]
    }
    body = sh.box(88.5, 68.5, 95.5, 75.5)
    order = [board.GetLayerName(l) for l in layers]
    sites = []
    summary = {}
    for n in DIGITAL:
        rows = []
        for (key, layer), g in sorted(pieces.items()):
            if key != n:
                continue
            for (other, side), h in sorted(pieces.items()):
                if other in DIGITAL:
                    continue
                gap = g.distance(h)
                row = dict(digital=n, layer=layer, analog=other, side=side, projected_gap_mm=round(gap, 5))
                rows.append(row)
                if gap > 0.25:
                    continue
                if gap > 0:
                    a, b = nearest_points(g, h)
                    row.update(digital_point_mm=list(a.coords[0]), analog_point_mm=list(b.coords[0]))
                else:
                    if "through" in [layer, side] or layer == side:
                        raise ValueError("Check direct copper contact")
                    lo, hi = sorted([order.index(layer), order.index(side)])
                    coverage = [l for l in order[lo + 1 : hi] if l in ground]
                    overlap = g.intersection(h)
                    row.update(
                        projected_overlap_mm2=round(overlap.area, 6),
                        bounds_mm=list(overlap.bounds),
                        full_ground_layers=[l for l in coverage if ground[l].covers(overlap)],
                    )
                sites.append(row)
        summary[n] = dict(
            minimum_projected_gap_mm=min(r["projected_gap_mm"] for r in rows),
            overlapping_layer_pairs=sum("full_ground_layers" in r for r in rows),
        )
    return dict(
        signal_sha256=digest,
        body_bounds_mm=list(body.bounds),
        layer_order=order,
        nominal_ground_mm2={l: round(p.intersection(body).area, 6) for l, p in ground.items()},
        analog_nets=sorted(names - set(DIGITAL)),
        digital=summary,
        nearby=sites,
        actual_package_present=False,
        signal_integrity_verified=False,
    )


if __name__ == "__main__":
    (HERE / "codec.json").write_text(json.dumps(screen(), indent=2) + "\n")
