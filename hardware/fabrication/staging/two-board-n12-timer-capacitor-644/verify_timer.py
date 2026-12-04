"""Reproduce the LTC4261 timer connection and the saved KiCad zone fills."""

import argparse
from pathlib import Path

import pcbnew

from hardware.fabrication.verify_power_pad_joins import physical_partitions
from hardware.fabrication.verify_power_surface_refill import filled_polygons, same_filled_area


def timer_partitions(board):
    opens, groups = physical_partitions(board)
    capacitor = board.FindFootprintByReference("N_C54")
    if capacitor.GetLayer() != pcbnew.B_Cu:
        raise ValueError("N_C54 must remain on the rear surface")
    origin = capacitor.GetPosition()

    def identity(pad):
        if pad.reference == "N_C54":
            return pad._replace(x=pad.x - origin.x, y=pad.y - origin.y)
        return pad

    return opens, {frozenset(identity(pad) for pad in group) for group in groups}


def verify(parent_path, candidate_path, refill=True):
    parent = pcbnew.LoadBoard(str(parent_path.resolve()))
    board = pcbnew.LoadBoard(str(candidate_path.resolve()))
    old_opens, old = timer_partitions(parent)
    ends = {"N_C54:1", "N_U23:20"}
    joined = {group for group in old if any(p.terminal in ends for p in group)}
    if len(joined) != 2 or any(len(group) != 1 for group in joined):
        raise ValueError("The parent must have an isolated controller and timing-capacitor terminal")
    expected = old - joined | {frozenset.union(*joined)}
    saved = timer_partitions(board)
    if saved != (old_opens - 1, expected):
        raise ValueError("The timer route changed an unexpected physical terminal group")
    source_group = next(group for group in saved[1] if any(p.terminal == "N_C54:2" for p in group))
    required_returns = {"N_U23:13", "N_R86:1"}
    if not required_returns.issubset({p.terminal for p in source_group}):
        raise ValueError("The timing return must reach the VEE pin and the source-side shunt land")
    if refill:
        before = filled_polygons(board)
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        after = filled_polygons(board)
        if before.keys() != after.keys() or any(
            not same_filled_area(shape, after[key]) for key, shape in before.items()
        ):
            raise ValueError("The independent refill differs from the saved copper")
        if timer_partitions(board) != saved:
            raise ValueError("The independent refill changed physical connections")
    return old_opens, saved[0]


if __name__ == "__main__":
    project = Path(__file__).resolve().parent
    name = "power_protection.kicad_pcb"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path,
                        default=project.parent / "two-board-pre-analog-permit-643" / name)
    parser.add_argument("--board", type=Path, default=project / name)
    parser.add_argument("--saved-only", action="store_true", help="Verify the saved copper without refilling")
    args = parser.parse_args()
    old, new = verify(args.parent, args.board, refill=not args.saved_only)
    print(f"Verified the timer connection and {old} to {new} open connections")
