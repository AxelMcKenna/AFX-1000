"""Compare the saved trial with S06 and the independently reviewed pin mapping."""

import hashlib
import json
import math
import sys
from pathlib import Path

import build
import pcbnew as pcb
import shapely as sh

sys.path.insert(0, str(build.HERE.parent / "power_completion"))
from check_feed_changes import outlines  # noqa: E402
from check_feed_corridors import pad_shape, xy  # noqa: E402
from check_supply_planes import fill  # noqa: E402
from verify_routing import pad_groups, placements, tracks, uid  # noqa: E402


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def gset(groups, source):
    return {
        tuple(sorted(p for p in source if groups[p] == group)) for group in set(groups[p] for p in source)
    }


def compare(b, source):
    old, now = placements(source), placements(b)
    assert {k: v for k, v in now.items() if v[0] != "A_U201"} == old and len(now) == len(old) + 1
    before = tracks(source)
    after = tracks(b)
    assert all(after[k] == v for k, v in before.items())
    zones = outlines(source)
    assert outlines(b) == {k: v for k, v in zones.items() if k not in build.RELEASE}
    src, g = pad_groups(source)
    pins, h = pad_groups(b)
    assert all(pins[k] == v for k, v in src.items()) and len(pins) == len(src) + 49
    assert gset(g, src) == gset(h, src)
    mapping = read(build.T / "review.json")["schematic_pins"]
    found = {}
    for k, (ref, n, net, _, _) in pins.items():
        if ref != "A_U201":
            continue
        fn, name = mapping[n]
        p = b.FindFootprintByReference(ref).FindPadByNumber(n)
        assert p.GetPinFunction() == fn
        peers = sum(h[k] == h[o] for o in src)
        if name is None:
            assert "no_connect" in p.GetPinType() and net.startswith("unconnected-(A_U201-") and not peers
        else:
            assert net == name and peers > 0, (n, net, peers)
        found[n] = peers
    assert len(found) == 49
    tally = dict(
        inherited_placements=len(old),
        inherited_copper_items=len(before),
        inherited_netted_pads=len(src),
        inherited_groups=len(set(g.values())),
        retained_zones=len(outlines(b)),
        reservation_keepouts_removed=sorted(build.RELEASE),
        connected=sum(bool(v) for v in found.values()),
        no_connect=sorted([int(n) for n, v in found.items() if not v]),
    )
    added = [t for t in b.GetTracks() if uid(t) not in before]
    return tally, added


def geometry(b, added):
    fp = b.FindFootprintByReference("A_U201")
    assert xy(fp.GetPosition()) == (92.0, 72.0) and fp.GetOrientationDegrees() == 90
    assert fp.IsExcludedFromBOM() and fp.IsExcludedFromPosFiles()
    ep = fp.FindPadByNumber("49")
    assert ep.GetNetname() == "LINK_AGND"
    vias = [t for t in added if isinstance(t, pcb.PCB_VIA)]
    epvias = [t for t in vias if pad_shape(ep).covers(sh.Point(xy(t.GetPosition())))]
    assert {xy(t.GetPosition()) for t in epvias} == {
        (92 + 1.36 * x, 72 + 1.36 * y) for x in [-1, 0, 1] for y in [-1, 0, 1]
    }
    assert all(t.GetNetname() == "LINK_AGND" and t.GetWidth(0) == 650000 for t in epvias)
    assert all(t.GetDrillValue() == 300000 for t in vias)
    pads = [pad_shape(p) for p in b.GetPads() if p.GetNumber() and uid(p) != uid(ep)]
    lands = sh.STRtree(pads)

    def gap(p):
        return p.distance(pads[lands.nearest(p)])

    barrel_gap = min(gap(sh.Point(xy(t.GetPosition()))) - 0.15 for t in vias)
    assert barrel_gap > 0
    box = fp.Reference().GetBoundingBox()
    text = sh.box(*xy(box.GetOrigin()), *xy(box.GetEnd()))
    text_gap = min(
        sh.Point(xy(t.GetPosition())).distance(text) - t.GetDrillValue() / 2e6
        for t in b.GetTracks()
        if isinstance(t, pcb.PCB_VIA)
    )
    assert text_gap > 0
    ground = {b.GetLayerName(l): fill(b, "LINK_AGND", l) for l in [4, 10, 14, 2]}
    for shape in ground.values():
        sh.prepare(shape)
    body = sh.box(88.5, 68.5, 95.5, 75.5)
    cover = {layer: round(geom.intersection(body).area, 5) for layer, geom in ground.items()}
    returns = []
    for t in vias:
        if t.GetNetname() != "LINK_AGND":
            continue
        point = sh.Point(xy(t.GetPosition()))
        layers = [l for l, g in ground.items() if g.covers(point)]
        annulus = point.buffer(t.GetWidth(0) / 2e6, quad_segs=64).difference(point.buffer(0.15, quad_segs=64))
        area = {l: round(g.intersection(annulus).area, 6) for l, g in ground.items()}
        assert area["In1.Cu"] > 0 and area["In4.Cu"] > 0
        returns.append(
            dict(
                xy_mm=list(point.coords[0]),
                exposed_pad=t in epvias,
                center_in_fill=layers,
                annulus_overlap_mm2=area,
            )
        )
    assert cover["In1.Cu"] == cover["In4.Cu"] == 49
    assert {tuple(v["xy_mm"]) for v in returns if not v["exposed_pad"]} == set(build.STITCHES)
    copper = {uid(t): t for t in added}
    paths = {}
    for pin, row in read(build.HERE / "routes.json").items():
        path = row["path"]
        vs = []
        length = 0
        for i, (a, c) in enumerate(zip(path, path[1:])):
            t = copper[build.uid(f"pin{pin}_{i}").AsString()]
            assert t.GetNetname() == row["net"]
            assert xy(t.GetStart()) == tuple(a[:2]) and xy(t.GetEnd()) == tuple(c[:2])
            if a[2] == c[2]:
                assert t.GetLayer() == build.LAYERS[a[2]] and t.GetWidth() == 200000
                length += math.dist(a[:2], c[:2])
            else:
                assert isinstance(t, pcb.PCB_VIA) and t.GetWidth(0) == 600000
                vs.append(list(a[:2]))
        paths[pin] = dict(
            net=row["net"],
            length_mm=round(length, 4),
            via_positions_mm=vs,
            nearest_new_ground_via_mm=[round(min(math.dist(v, r["xy_mm"]) for r in returns), 4) for v in vs],
        )
    return dict(
        added_segments=len(added) - len(vias),
        new_vias=len(vias),
        thermal_vias=len(epvias),
        ground_stitches=len(returns) - len(epvias),
        min_drill_to_other_lands_mm=round(barrel_gap, 5),
        min_reference_box_to_via_drill_mm=round(text_gap, 5),
        body_ground_coverage_mm2=cover,
        ground_vias=sorted(returns, key=lambda x: x["xy_mm"]),
        routes=paths,
    )


def audit(folder):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    src = build.S / build.BOARD
    board = folder / build.BOARD
    before, b = [pcb.LoadBoard(str(f.resolve())) for f in [src, board]]
    check, added = compare(b, before)
    return dict(
        status="UNVERIFIED PACKAGE. DO NOT FABRICATE.",
        source_sha256=digest(src),
        board_sha256=digest(board),
        routes_sha256=digest(build.HERE / "routes.json"),
        connectivity=check,
        layout=geometry(b, added),
    )


if __name__ == "__main__":
    print(json.dumps(audit(Path(sys.argv[1])), indent=2))
