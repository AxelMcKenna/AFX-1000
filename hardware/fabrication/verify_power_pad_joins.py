"""Verify specified new connections between fixed physical lands and reproduce the saved copper."""

import argparse
import hashlib
import json
from pathlib import Path
from typing import NamedTuple

import pcbnew

from hardware.fabrication.verify_power_surface_refill import filled_polygons, pad_groups, same_filled_area


class PhysicalPad(NamedTuple):
    reference: str
    number: str
    x: int
    y: int
    layers: tuple
    shape: int
    width: int
    height: int
    orientation: float
    net: str

    @property
    def terminal(self):
        return f"{self.reference}:{self.number}"


def identify_pad_partitions(board):
    """Return opens, the runtime UUID map and the partition keyed by physical lands."""
    opens, groups = pad_groups(board)
    keys = {}
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            if not pad.GetNumber() or not pad.GetNetCode():
                continue
            position, size = pad.GetPosition(), pad.GetSize()
            key = PhysicalPad(
                footprint.GetReference(), pad.GetNumber(), position.x, position.y,
                tuple(int(layer) for layer in pad.GetLayerSet().Seq()),
                int(pad.GetShape()), size.x, size.y, round(pad.GetOrientationDegrees(), 8),
                pad.GetNetname(),
            )
            uid = pad.m_Uuid.AsString()
            if uid in keys:
                raise ValueError(f"Duplicate pad UUID for {key.terminal}")
            keys[uid] = key
    if len(set(keys.values())) != len(keys):
        raise ValueError("Ambiguous coincident physical lands share the same key")
    return opens, keys, {frozenset(keys[uid] for uid in group) for group in groups}


def physical_partitions(board):
    """Use stable physical keys when legacy pads receive new UUIDs on each load."""
    opens, _, groups = identify_pad_partitions(board)
    return opens, groups


def verify(parent_path, board_path, joins, refill=True):
    parent_path, board_path = Path(parent_path).resolve(), Path(board_path).resolve()
    parent = pcbnew.LoadBoard(str(parent_path))
    board = pcbnew.LoadBoard(str(board_path))
    old_opens, expected = physical_partitions(parent)
    merged = []
    for left, right in joins:
        groups = []
        for terminal in (left, right):
            matched = [group for group in expected if any(p.terminal == terminal for p in group)]
            if len(matched) != 1:
                raise ValueError(f"{terminal} resolves to {len(matched)} connected groups")
            groups.append(matched[0])
        a, b = groups
        if a == b:
            raise ValueError(f"{left} and {right} already share copper")
        if len({pad.net for pad in a | b}) != 1:
            raise ValueError(f"{left} and {right} belong to different schematic nets")
        expected = expected - {a, b} | {a | b}
        merged.append(sorted(sorted(p.terminal for p in group) for group in groups))
    saved = physical_partitions(board)
    if saved != (old_opens - len(merged), expected):
        raise ValueError("Saved board has an unexpected open count or physical pad group")
    if refill:
        before = filled_polygons(board)
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        after = filled_polygons(board)
        different = [
            (zone, layer) for zone, layer in sorted(before.keys() | after.keys())
            if (zone, layer) not in before or (zone, layer) not in after
            or not same_filled_area(before[zone, layer], after[zone, layer])
        ]
        if different:
            details = ", ".join(f"{zone} on {layer}" for zone, layer in different)
            raise ValueError(f"Independent refill differs from saved copper in {details}")
        if physical_partitions(board) != saved:
            raise ValueError("Independent refill changed physical connectivity")
    return {
        "parent_sha256": hashlib.sha256(parent_path.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(board_path.read_bytes()).hexdigest(),
        "kicad_version": pcbnew.GetBuildVersion(),
        "baseline_opens": old_opens,
        "native_opens": saved[0],
        "verified_pad_joins": len(merged),
        "joined_parent_groups": merged,
        "all_named_pad_partitions_match_expected": True,
        "all_physical_land_partitions_match_expected": True,
        "saved_refill_reproduced": refill,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--join", nargs=2, action="append", default=[], metavar=("REF:PIN", "REF:PIN"))
    args = parser.parse_args()
    print(json.dumps(verify(args.parent, args.candidate, args.join), indent=2))
