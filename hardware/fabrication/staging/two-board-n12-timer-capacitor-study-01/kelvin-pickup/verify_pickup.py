"""Verify the independent force and sense connections on the LTC4261 shunt trial."""

import argparse
import hashlib
import json
import multiprocessing
from pathlib import Path

import pcbnew

from hardware.fabrication.verify_power_pad_joins import physical_partitions


def terminal_group(partition, terminal):
    return next(
        {land.terminal for land in group}
        for group in partition
        if any(land.terminal == terminal for land in group)
    )


def read_partition(path, cut_id=None):
    board = pcbnew.LoadBoard(str(path))
    if cut_id:
        item = next(t for t in board.GetTracks() if t.m_Uuid.AsString() == cut_id)
        board.Remove(item)
        item.thisown = True
    return physical_partitions(board)


def verify(parent, candidate, geometry, worker):
    if hashlib.sha256(parent.read_bytes()).hexdigest() != geometry["parent_sha256"]:
        raise ValueError("Wrong parent PCB")
    before_opens, before = worker.apply(read_partition, (parent,))
    after_opens, after = worker.apply(read_partition, (candidate,))
    if before_opens != after_opens or before != after:
        raise ValueError("Uncut trial changed the native physical connectivity")

    expected_group = terminal_group(after, "N_R86:1")
    if not {"N_U23:13", "N_C54:2", "P_J2:5", "N_J4:1"} <= expected_group:
        raise ValueError("The uncut shunt, local VEE, timer and power contacts must be joined")

    cuts = {}
    for role, position in (("kelvin", 0), ("force", -1)):
        cut_id = [uid for kind, uid, tag in geometry["additions"]
                  if kind == "segment" and role == tag][position]
        cut_opens, partition = worker.apply(read_partition, (candidate, cut_id))
        shunt = terminal_group(partition, "N_R86:1")
        excluded = expected_group - shunt
        if cut_opens != after_opens + 1 or not excluded:
            raise ValueError(f"Cutting {role} should split one physical group")

        power = {"P_J2:5", "N_J4:1"}
        controller = {"N_U23:13", "N_C54:2"}
        attached, detached = (power, controller) if role == "kelvin" else (controller, power)
        if not attached <= shunt or not detached <= excluded:
            raise ValueError(f"Incorrect shunt-side contacts after cutting {role}")
        cuts[role] = {
            "segment_uuid": cut_id,
            "opens_after_cut": cut_opens,
            "attached_to_shunt": sorted(shunt),
            "detached_from_shunt": sorted(excluded),
        }
    return {
        "kicad": pcbnew.GetBuildVersion(),
        "parent_sha256": geometry["parent_sha256"],
        "board_sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
        "opens": after_opens,
        "all_unmodified_physical_groups_match": True,
        "cuts": cuts,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    spec = json.loads(Path(__file__).with_name("geometry.json").read_text())
    # Load each board in a fresh KiCad context, including each independent cut.
    with multiprocessing.get_context("spawn").Pool(1, maxtasksperchild=1) as worker:
        report = verify(args.parent, args.candidate, spec, worker)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
