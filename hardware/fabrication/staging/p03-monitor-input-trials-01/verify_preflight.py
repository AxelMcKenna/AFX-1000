"""Reproduce physical pad connectivity reported in a P03 monitor trial manifest."""

import argparse
import hashlib
import json
from pathlib import Path

import pcbnew

from hardware.fabrication.verify_power_surface_refill import pad_groups


def inspect(board_path, expected_hash):
    assert hashlib.sha256(board_path.read_bytes()).hexdigest() == expected_hash
    board = pcbnew.LoadBoard(str(board_path))
    count, groups = pad_groups(board)
    identities = {}
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            if not pad.GetNetCode() or not pad.GetNumber():
                continue
            position = pad.GetPosition()
            size = pad.GetSize()
            identity = (footprint.GetReference(), pad.GetNumber(), position.x,
                        position.y, pad.GetLayerName(), pad.GetShape(), size.x,
                        size.y, round(pad.GetOrientationDegrees(), 8))
            uid = pad.m_Uuid.AsString()
            if uid in identities:
                raise ValueError(f"Duplicate runtime pad UUID {uid}")
            identities[uid] = identity

    if len(set(identities.values())) != len(identities):
        raise ValueError("Physical pad identities are ambiguous")
    partitions = {frozenset(identities[u] for u in group) for group in groups}
    assert set().union(*partitions) == set(identities.values())
    return count, identities, partitions


def verify(manifest, parent, trial):
    evidence = json.loads(manifest.read_text())
    before, old_ids, expected = inspect(parent, evidence["parent_sha256"])
    after, new_ids, actual = inspect(trial, evidence["trial_sha256"])
    assert set(old_ids.values()) == set(new_ids.values())
    shared = old_ids.keys() & new_ids.keys()
    assert all(old_ids[uid] == new_ids[uid] for uid in shared)

    review = evidence["native_connectivity"]
    for connection in review["verified_new_connections"]:
        names = set(connection)
        touched = {group for group in expected
                   if any(f"{pad[0]}:{pad[1]}" in names for pad in group)}
        assert len(touched) == 2
        merged = frozenset.union(*touched)
        assert names <= {f"{pad[0]}:{pad[1]}" for pad in merged}
        expected.difference_update(touched)
        expected.add(merged)
    assert after == before - len(review["verified_new_connections"])
    assert (before, after) == (review["parent_opens"], review["trial_opens"])
    assert actual == expected
    return {"parent_opens": before, "trial_opens": after,
            "physical_pads": len(old_ids), "shared_uuids": len(shared),
            "matched_by_physical_identity_only": len(old_ids) - len(shared),
            "verified_new_connections": len(review["verified_new_connections"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("parent", type=Path)
    parser.add_argument("trial", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.manifest, args.parent, args.trial), indent=2))
