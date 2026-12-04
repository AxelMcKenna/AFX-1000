"""Recheck the N_C97 placement, its physical connections and the saved power-plane fills."""

import argparse
from pathlib import Path

import pcbnew

from hardware.fabrication.verify_power_pad_joins import physical_partitions
from hardware.fabrication.verify_power_surface_refill import filled_polygons, same_filled_area


def placement_partitions(board):
    opens, groups = physical_partitions(board)
    moved = [p for group in groups for p in group if p.reference == "N_C97"]
    if sorted(p.number for p in moved) != ["1", "2"]:
        raise ValueError("The moving capacitor must have exactly two numbered physical lands")

    def identity(pad):
        if pad.reference == "N_C97":
            # Its center, physical side and orientation change with the footprint.
            return (pad.reference, pad.number, pad.net, pad.shape, pad.width, pad.height)
        return pad

    return opens, {frozenset(identity(pad) for pad in group) for group in groups}


def verify(parent_path, board_path, refill=True):
    parent = pcbnew.LoadBoard(str(parent_path.resolve()))
    board = pcbnew.LoadBoard(str(board_path.resolve()))
    for source, expected in [(parent, pcbnew.F_Cu), (board, pcbnew.B_Cu)]:
        capacitor = source.FindFootprintByReference("N_C97")
        if not capacitor or capacitor.GetLayer() != expected:
            raise ValueError("The capacitor placement has an unexpected mounting side")
    saved = placement_partitions(board)
    if placement_partitions(parent) != saved:
        raise ValueError("Relocation changed the open count or a group of physical lands")
    if refill:
        before = filled_polygons(board)
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        after = filled_polygons(board)
        if before.keys() != after.keys() or any(
            not same_filled_area(shape, after[key]) for key, shape in before.items()
        ):
            raise ValueError("Independent refill differs from saved copper")
        if placement_partitions(board) != saved:
            raise ValueError("Refill changed the open count or a group of physical lands")
    return saved[0], sum(len(group) for group in saved[1])


if __name__ == "__main__":
    project = Path(__file__).resolve().parent
    name = "power_protection.kicad_pcb"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path,
                        default=project.parent / "two-board-n12-overvoltage-reference-639" / name)
    parser.add_argument("--board", type=Path, default=project / name)
    parser.add_argument("--saved-only", action="store_true", help="Check the saved board without refilling")
    args = parser.parse_args()
    opens, lands = verify(args.parent, args.board, refill=not args.saved_only)
    print(f"Verified {lands} physical lands and {opens} open connections")
