"""Check saved 19 V back copper near the regulator and both capacitors.

Use KiCad 10 Python bindings and Shapely 2. The erosion test measures a
uniform copper corridor from the pad to the nearby plated bank. Terminal
areas are included in the erosion. It is not a thermal or impedance model.
"""
import hashlib
import json
from pathlib import Path
import sys

import pcbnew as pcb
from shapely import LineString, Point, box, get_parts, union_all

from check_feed_corridors import pad_shape, xy
from check_supply_planes import fill
from check_supply_revision import require

NET = "PWR_P19_SRC"
BANKS = {
    "P_C37": [(41.5, 171), (42.5, 171.5), (44.5, 171), (45.5, 171)],
    "P_C38": [(41, 165), (42, 165.5), (42, 166.5), (42, 167.5)],
}
WINDOW = box(38, 158, 57, 179)


def corridor(copper, a, b):
    # Both regions must contact the same connected component after shrinking.
    def joined(distance):
        part = copper.buffer(-distance, quad_segs=12) if distance else copper
        return any(p.intersects(a) and p.intersects(b) for p in get_parts(part))

    require(joined(0), "Disconnected local 19 V route")
    lo, hi = 0, 10
    for _ in range(15):
        mid = (lo + hi) / 2
        if joined(mid):
            lo = mid
        else:
            hi = mid
    return round(2 * lo, 3)


def measure(folder):
    path = folder / "power_protection.kicad_pcb"
    board = pcb.LoadBoard(str(path.resolve()))
    pours = fill(board, NET, pcb.B_Cu).intersection(WINDOW)
    shapes = [pours]
    holes, contacts = [], {}
    for track in board.GetTracks():
        if not track.IsOnLayer(pcb.B_Cu) or track.GetNetname() != NET:
            continue
        if isinstance(track, pcb.PCB_VIA):
            pos = xy(track.GetPosition())
            if not WINDOW.covers(Point(pos)):
                continue
            radius = track.GetWidth(pcb.B_Cu) / 2e6
            contacts[pos] = Point(pos).buffer(radius)
            shapes.append(contacts[pos])
            holes.append(Point(pos).buffer(track.GetDrillValue() / 2e6))
        else:
            require(not isinstance(track, pcb.PCB_ARC), "Arc needs a separate model")
            line = LineString([xy(track.GetStart()), xy(track.GetEnd())])
            if line.intersects(WINDOW):
                shapes.append(line.buffer(track.GetWidth() / 2e6))
    terminals = {}
    for ref in BANKS:
        pad = board.FindFootprintByReference(ref).FindPadByNumber("1")
        require(pad.IsOnLayer(pcb.B_Cu) and pad.GetNetname() == NET, ref)
        terminals[ref] = pad_shape(pad)
        shapes.append(terminals[ref])
    copper = union_all(shapes).intersection(WINDOW).difference(union_all(holes))
    results = {}
    for ref, sites in BANKS.items():
        pad = terminals[ref]
        bank = union_all([contacts[p] for p in sites])
        # Recompute with only the target bank bores treated as solid. This
        # separates the approach width from the fixed annular-ring geometry.
        approach = copper.union(bank)
        results[ref] = dict(land_mm2=round(pad.area, 5),
                            land_covered_by_pour_mm2=round(pad.intersection(pours).area, 5),
                            via_positions_mm=sites,
                            rim_corridor_mm=corridor(copper, pad, bank),
                            approach_to_solid_bank_mm=corridor(approach, pad, bank))
    return dict(board_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                window_mm=WINDOW.bounds, pour_mm2=round(pours.area, 5),
                local_copper_excluding_holes_mm2=round(copper.area, 5),
                local_net_vias=len(contacts), paths=results)


if __name__ == "__main__":
    print(json.dumps([measure(Path(arg)) for arg in sys.argv[1:]], indent=2))
