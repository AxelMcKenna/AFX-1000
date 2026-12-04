"""Check the P_U25 package correction against the three-input routing trial."""

import argparse
import hashlib
import json
from pathlib import Path

import pcbnew

from verify_preflight import inspect


def physical_port(identity):
    if identity.reference == "P_U25":
        return identity._replace(shape=pcbnew.PAD_SHAPE_RECT, width=1220000, height=400000)
    return identity


def corrected_shapes(ids, expected):
    pads = [key for key in ids.values() if key.reference == "P_U25"]
    assert len(pads) == 16
    assert {key.number for key in pads} == {str(i) for i in range(1, 17)}
    assert all((key.shape, key.width, key.height) == expected for key in pads)
    assert len({physical_port(key) for key in ids.values()}) == len(ids)


def verify(manifest, parent, project):
    data = json.loads(manifest.read_text())
    patch = data["patch_proof"]
    for name, checksum in patch["reconstructed_files"].items():
        assert hashlib.sha256((project / name).read_bytes()).hexdigest() == checksum
    before, a, old = inspect(parent, patch["parent_three_input_sha256"])
    board = project / "power_protection.kicad_pcb"
    after, b, new = inspect(board, patch["reconstructed_files"][board.name])
    corrected_shapes(a, (pcbnew.PAD_SHAPE_ROUNDRECT, 1650000, 400000))
    corrected_shapes(b, (pcbnew.PAD_SHAPE_RECT, 1220000, 400000))
    for uid in a.keys() & b.keys():
        assert physical_port(a[uid]) == physical_port(b[uid])
    original = {frozenset(physical_port(key) for key in group) for group in old}
    corrected = {frozenset(physical_port(key) for key in group) for group in new}
    assert before == after == data["native_connectivity"]["trial_opens"]
    assert original == corrected
    return {"opens": after, "physical_pads": len(b), "updated_P_U25_lands": 16}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("parent", type=Path)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.manifest, args.parent, args.project), indent=2))
