"""Verify the three LTC2910 joins across the intentional GN16 package change."""
import argparse
import hashlib
import json
from pathlib import Path

import pcbnew as k
from hardware.fabrication.verify_power_pad_joins import identify_pad_partitions
from hardware.fabrication.verify_power_surface_refill import filled_polygons, same_filled_area

JOINS = (("P_R300:2", "P_U25:1"), ("P_R302:2", "P_U25:2"), ("P_R312:2", "P_U25:7"))

def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def partitions(board, corrected):
    opens, ids, groups = identify_pad_partitions(board)
    monitor = [pad for pad in ids.values() if pad.reference == "P_U25"]
    if {str(i) for i in range(1, 17)} != {p.number for p in monitor} or len(monitor) != 16:
        raise ValueError("Unexpected physical monitor land count")
    form = (k.PAD_SHAPE_RECT, 1220000, 400000) if corrected else (k.PAD_SHAPE_ROUNDRECT, 1650000, 400000)
    if any((p.shape, p.width, p.height) != form for p in monitor):
        raise ValueError("Unexpected LTC2910 land dimensions or shape")
    # Keep all native pad identity fields except the GN16 drawing's deliberate size/shape changes.
    def key(p):
        return p._replace(shape=-1, width=0) if p.reference == "P_U25" else p
    normalized = {uid: key(p) for uid, p in ids.items()}
    if len(set(normalized.values())) != len(normalized):
        raise ValueError("Pad identity collision after GN16 normalization")
    return opens, normalized, {frozenset(key(p) for p in g) for g in groups}

def verify(parent_path, path, refill=True):
    old = k.LoadBoard(str(parent_path))
    board = k.LoadBoard(str(path))
    parent_opens, old_ids, expected = partitions(old, False)
    opens, ids, saved = partitions(board, True)
    shared = old_ids.keys() & ids.keys()
    if set(old_ids.values()) != set(ids.values()) or any(old_ids[u] != ids[u] for u in shared):
        raise ValueError("Unexpected physical pad or electrical change")
    merged = []
    for pair in JOINS:
        members = []
        for pin in pair:
            candidates = [g for g in expected if any(p.terminal == pin for p in g)]
            if len(candidates) != 1:
                raise ValueError(f"{pin} does not identify one parent component")
            members.append(candidates[0])
        left, right = members
        if left == right or len({pad.net for pad in left | right}) != 1:
            raise ValueError(f"{pair} is not a new same-net join")
        expected = expected - {left, right} | {left | right}
        merged.append(sorted(sorted(p.terminal for p in group) for group in members))
    if saved != expected or opens != parent_opens - len(JOINS):
        raise ValueError("Unexpected physical connectivity")
    zone_count = None
    if refill:
        before = filled_polygons(board)
        k.ZONE_FILLER(board).Fill(board.Zones())
        after = filled_polygons(board)
        if before.keys() != after.keys() or any(not same_filled_area(g, after[key]) for key, g in before.items()):
            raise ValueError("Independent refill changed saved copper")
        refilled_opens, _, observed = partitions(board, True)
        if (refilled_opens, observed) != (opens, saved):
            raise ValueError("Independent refill changed physical connectivity")
        zone_count = len(after)
    return {
        "parent_sha256": checksum(parent_path),
        "candidate_sha256": checksum(path),
        "kicad_version": k.GetBuildVersion(),
        "baseline_opens": parent_opens,
        "native_opens": opens,
        "verified_pad_joins": len(merged),
        "joined_parent_groups": merged,
        "adapted_GN16_lands": 16,
        "net_assigned_physical_pads": len(ids),
        "shared_persistent_pad_uuids": len(shared),
        "all_physical_land_partitions_match_expected": True,
        "saved_refill_reproduced": refill,
        "independently_verified_zone_layers": zone_count,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("board", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--saved-only", action="store_true")
    args = parser.parse_args()
    result = verify(args.parent, args.board, not args.saved_only)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(f"{result['baseline_opens']} -> {result['native_opens']} opens across {result['net_assigned_physical_pads']} physical lands")
