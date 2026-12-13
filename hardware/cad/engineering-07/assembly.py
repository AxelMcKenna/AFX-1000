"""Update the S06 envelope set in board coordinates for both candidate PCBs."""

import json
from hashlib import sha256
from pathlib import Path
import pcbnew as pcb
import shapely as sh

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
SOURCE = CAD / "engineering-06"


def read(p):
    return json.loads(p.read_text())


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def poses(path):
    b = pcb.LoadBoard(str(path))
    return {
        f.GetReference(): (
            *[round(u / 1e6, 6) for u in f.GetPosition()],
            int(f.GetOrientationDegrees()),
            f.IsFlipped(),
        )
        for f in b.GetFootprints()
    }


def main():
    capture = read(CAD / "assembly_workflow/pcb_updates/r125/capture.json")
    base = read(SOURCE / "power/envelopes.json")
    assert base["freshness_key"] == read(SOURCE / "power/mechanical-freshness.json")["freshness_key"]
    boxes = {r: (a, z) for r, a, z in base["component_envelopes"]}
    assert len(boxes) == len(base["component_envelopes"])
    boards = {
        "signal": HERE / "signal/signal_main.kicad_pcb",
        "power": CAD / "p06_contact_trial/power/power_protection.kicad_pcb",
    }
    changes = {}
    for role, path in boards.items():
        board_z = next(row["z"] for row in capture["boards"] if row["id"] == role)
        old = poses(SOURCE / role / path.name)
        new = poses(path)
        assert set(new) - set(old) == ({"A_U201"} if role == "signal" else set()) and old.keys() <= new.keys()
        for ref, (x, y, angle, back) in new.items():
            if old.get(ref) == new[ref]:
                continue
            changes[ref] = [old.get(ref), new[ref]]
            if ref == "A_U201":
                # Use the trial courtyard and a provisional 1.5 mm height allowance.
                boxes[ref] = (
                    [x - 4.2, y - 4.2, x + 4.2, y + 4.2],
                    [round(board_z + 1.24, 4), round(board_z + 1.96 + 1.5, 4)],
                )
                continue
            ox, oy, oa, ob = old[ref]
            a, z = boxes[ref]
            assert abs((a[0] + a[2]) / 2 - ox) < 0.001 and abs((a[1] + a[3]) / 2 - oy) < 0.001
            w, h = (a[2] - a[0]) / 2, (a[3] - a[1]) / 2
            assert (angle - oa) % 90 == 0
            if (angle - oa) % 180:
                w, h = h, w
            if ob != back:
                assert role == "signal"
                # Keep the asymmetric allowances used by check_envelopes.py.
                height = board_z - 0.2 - z[0] if ob else z[1] - board_z - 1.96
                assert height > 0
                levels = (
                    [board_z - 0.2 - height, board_z + 0.2]
                    if back
                    else [board_z + 1.24, board_z + 1.96 + height]
                )
                z = [round(v, 4) for v in levels]
            boxes[ref] = ([round(v, 5) for v in [x - w, y - h, x + w, y + h]], z)
    assert not any(r in changes for r, _, _ in base["tail_envelopes"])
    rows = [[ref, *boxes[ref]] for ref in sorted(boxes)]
    shapes = [sh.box(*a) for r, a, z in rows]
    i, j = sh.STRtree(shapes).query(shapes, predicate="intersects")
    hits = []
    for m, n in zip(i, j):
        if m >= n:
            continue
        r, a, z = rows[m]
        t, c, d = rows[n]
        depth = min(z[1], d[1]) - max(z[0], d[0])
        area = shapes[m].intersection(shapes[n]).area
        if area > 1e-6 and depth > 1e-6:
            hits.append([r, t, round(area, 5), round(depth, 4)])
    original = {ref: (sh.box(*a), z) for ref, a, z in base["component_envelopes"]}
    for r, t, area, depth in hits:
        left, x = original[r]
        right, y = original[t]
        assert round(left.intersection(right).area, 5) == area
        assert round(min(x[1], y[1]) - max(x[0], y[0]), 4) == depth
    print("Unchanged component envelope intersections", hits)
    assert not any(set(h[:2]) & changes.keys() for h in hits)
    result = dict(
        boards={r: digest(p) for r, p in boards.items()},
        changed_poses=changes,
        intersections=sorted(hits),
        component_envelopes=rows,
        tail_envelopes=base["tail_envelopes"],
        installed_fit_verified=False,
        heights_verified=False,
    )
    (HERE / "assembly.json").write_text(json.dumps(result, indent=1) + "\n")
    lines = [
        "// Board coordinates, mm. Screening volumes only. Orange identifies revised parts. Red identifies overlapping envelopes.",
        "module part(a,z){translate([a[0],a[1],z[0]]) cube([a[2]-a[0],a[3]-a[1],z[1]-z[0]]);}",
        "module boards(){",
    ]
    for board in capture["boards"]:
        lines.append(
            f'color("#18594b") translate([0,0,{board["z"]}]) linear_extrude({board["thickness"]}) polygon({board["outline"]});'
        )
    lines += ["}", "module components(){"]
    for ref, a, z in rows + base["tail_envelopes"]:
        color = "#ff9846" if ref in changes else "#ba4163" if any(ref in h[:2] for h in hits) else "#546678"
        lines.append(f'color("{color}") part({a},{z}); // {ref}')
    lines += ["}", "boards();", "components();"]
    (HERE / "assembly.scad").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
