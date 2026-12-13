"""Native geometric checks of the P06 rear contact trial. Requires KiCad 10."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
SOURCE = CAD / "engineering-06/power"
NAME = "power_protection.kicad_pcb"
sys.path[:0] = [str(CAD / "power_completion"), str(CAD / "pcb_review_06")]
from check_feed_changes import outlines  # noqa: E402
from check_feed_corridors import pad_shape, polygons, xy  # noqa: E402
from check_supply_planes import fill  # noqa: E402
from contact_options import GAP, option  # noqa: E402
from fit import rectangle  # noqa: E402
from verify_routing import pad_groups, placements, tracks  # noqa: E402


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_changes(before, after):
    fp, fq = placements(before), placements(after)
    assert fp.keys() == fq.keys()
    moves = {}
    for key, (ref, (x, y), angle, layer) in fp.items():
        if fp[key] == fq[key]:
            continue
        b = fq[key][1][1]
        assert fq[key] == (ref, (x, b), angle, pcb.B_Cu) and layer == pcb.B_Cu
        moves[ref] = [0, (b - y) / 1e6]
    assert moves == {"P_C101": [0, -0.3], "P_C241": [0, 0.32], "P_R241": [0, 0.23]}
    assert outlines(before) == outlines(after)
    old, new = tracks(before), tracks(after)
    assert len(new) == len(old) + 1
    assert set(old) <= set(new)
    changed = {key for key, row in old.items() if new[key] != row}
    assert changed == {"3ba52ea7-e46e-5272-a312-eee46341ed7f"}
    (key,) = changed
    assert new[key] == ("PWR_AGND", (197575000, 121000000), (197575000, 123375000), pcb.B_Cu, 650000, None)
    assert old[key][1] == (197575000, 122250000)
    (added,) = set(new) - set(old)
    assert new[added] == ("PWR_DC_IN", (194625000, 122425000), (194625000, 121000000), pcb.B_Cu, 600000, None)
    a, g = pad_groups(before)
    b, h = pad_groups(after)
    assert g == h and a.keys() == b.keys()
    for key, (ref, pin, net, (x, y), layers) in a.items():
        dy = round(moves.get(ref, [0, 0])[1] * 1e6)
        assert b[key] == (ref, pin, net, (x, y + dy), layers)
    return moves, dict(
        pads=len(a),
        groups=len(set(g.values())),
        vias=sum(t[-1] is not None for t in old.values()),
        zones=len(outlines(after)),
        added_segment=added,
        extended_segment=next(iter(changed)),
    )


def contacts(board, moves):
    data = read(SOURCE / "envelopes.json")
    regions = read(SOURCE / "thermal-regions.json")
    options = read(SOURCE / "contact-options.json")
    assert regions["board_sha256"] == options["board_sha256"] == digest(SOURCE / NAME)
    fresh = read(SOURCE / "mechanical-freshness.json")
    assert not fresh["errors"]
    assert fresh["freshness_key"] == data["freshness_key"] == options["freshness_key"]
    assert fresh["source_sha256"][fresh["selected_pcbs"]["power"]] == digest(SOURCE / NAME)
    capture = CAD.parent.parent / fresh["mechanical_capture"]
    assert digest(capture) == fresh["source_sha256"][fresh["mechanical_capture"]]
    base = next(b["z"] for b in read(capture)["boards"] if b["id"] == "power")
    obstacles = []
    courts = {}
    moved_pads = []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        court = fp.GetCourtyard(pcb.B_CrtYd)
        if court.OutlineCount():
            courts[ref] = sh.union_all(list(polygons(court)))
            obstacles.append(courts[ref])
        for p in fp.Pads():
            if p.GetDrillSize().x:
                area = pad_shape(p)
                if p.GetAttribute() == pcb.PAD_ATTRIB_NPTH:
                    area = area.union(sh.Point(xy(p.GetPosition())).buffer(2.4))
                obstacles.append(area)
            elif p.IsOnLayer(pcb.B_Mask) or p.IsOnLayer(pcb.B_Paste):
                area = pad_shape(p)
                obstacles.append(area)
                if ref in moves:
                    moved_pads.append((ref + "." + p.GetNumber(), area))
    assert len(moved_pads) == 6
    vias = [t for t in board.GetTracks() if isinstance(t, pcb.PCB_VIA)]
    near = [(sh.Point(xy(t.GetPosition())), t.GetDrillValue() / 2e6) for t in vias]
    pad_gaps = {r: round(min(g.distance(pt) - radius for pt, radius in near), 6) for r, g in moved_pads}
    assert min(pad_gaps.values()) > 0
    court_gaps = {r: round(min(courts[r].distance(g) for n, g in courts.items() if r != n), 6) for r in moves}
    assert min(court_gaps.values()) > 0
    translated = []
    for ref, (a, b, c, d), z in data["component_envelopes"] + data["tail_envelopes"]:
        if z[0] >= base:
            continue
        dy = moves.get(ref, [0, 0])[1]
        if ref in moves:
            translated.append(ref)
        obstacles.append(sh.box(a, b + dy, c, d + dy))
    assert sorted(translated) == sorted(moves)
    raw = sh.union_all(obstacles)
    avoid = raw.buffer(GAP + 0.002, quad_segs=16, join_style=2)
    ground = fill(board, "PWR_AGND", pcb.B_Cu)
    rows = {}
    for ref, region in regions["projected_regions"].items():
        window = sh.box(*region["projection_bounds_mm"])
        center = region["candidate_pose_mm_deg"][:2]
        assert xy(board.FindFootprintByReference(ref).GetPosition()) == tuple(center)
        previous = sh.geometry.shape(options["options"][ref]["polygon"])
        patch = option(window, avoid.intersection(window.buffer(1)))
        assert patch.buffer(0.000001).covers(previous)
        patch = sh.set_precision(patch, 0.00001)
        rect = rectangle(patch, 0.15, center)
        if ref in ("P_U101", "P_U22"):
            assert rectangle(previous, 0.15, center) is None
        assert rect, ref
        a, b, c, d = rect["bounds_mm"]
        guard = sh.box(a - 0.15, b - 0.15, c + 0.15, d + 0.15)
        assert window.buffer(1e-7).covers(guard)
        assert guard.distance(raw) >= GAP
        rows[ref] = dict(
            rectangle=rect,
            window_mm=list(window.bounds),
            center_mm=center,
            available_mm2=round(patch.area, 5),
            before_mm2=round(previous.area, 5),
            swept_clearance_mm=round(guard.distance(raw), 5),
        )
        if ref in ("P_U101", "P_U22"):
            current = sh.box(a, b, c, d)
            rows[ref].update(
                polygon=sh.geometry.mapping(patch),
                saved_ground_fill_overlap_mm2=round(ground.intersection(current).area, 5),
                through_vias_touching_sweep=[
                    list(pt.coords[0]) for pt, radius in near if guard.distance(pt) <= radius
                ],
            )
    # Restrict a second design to areas away from open drill barrels.
    footprints = {"P_U101": (195.5, 123.1, 198, 124.6), "P_U22": (229.25, 142.25, 232.75, 143.75)}
    for ref, bounds in footprints.items():
        contact = sh.box(*bounds)
        guard = contact.buffer(0.15, join_style="mitre")
        owners = set()
        for t in board.GetTracks():
            if isinstance(t, pcb.PCB_VIA) or t.GetLayer() != pcb.B_Cu:
                continue
            a, b = xy(t.GetStart()), xy(t.GetEnd())
            if sh.LineString([a, b]).distance(guard) < t.GetWidth() / 2e6:
                owners.add(t.GetNetname())
        bore_gap = min(guard.distance(pt) - radius for pt, radius in near)
        assert bore_gap >= 0.30
        assert guard.distance(raw) >= 0.30
        assert sh.geometry.shape(rows[ref]["polygon"]).covers(guard)
        rows[ref]["insulator"] = dict(
            bounds_mm=list(bounds),
            saved_ground_fill_overlap_mm2=round(ground.intersection(contact).area, 5),
            min_drill_edge_clearance_mm=round(bore_gap, 5),
            clearance_mm=round(guard.distance(raw), 5),
            traces_in_swept_area=sorted(owners),
        )
    return rows, court_gaps, pad_gaps


def run(folder):
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    original, trial = [pcb.LoadBoard(str((p / NAME).resolve())) for p in [SOURCE, folder]]
    moves, checks = check_changes(original, trial)
    rows, courts, gaps = contacts(trial, moves)
    return dict(
        source_sha256=digest(SOURCE / NAME),
        candidate_sha256=digest(folder / NAME),
        moves_mm=moves,
        checks=checks,
        rear_courtyard_gap_mm=courts,
        via_drill_to_moved_pad_mm=gaps,
        contacts=rows,
        thermal_performance_verified=False,
        isolation_verified=False,
        installed_fit_verified=False,
    )


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2))
